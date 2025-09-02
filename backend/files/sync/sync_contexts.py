from contextlib import ExitStack, contextmanager
import os
from typing import List
from api.dependencies import Dependencies
from backend.files.excel_git import create_debug_tag, find_commit_by_message, get_short_commit_hash, git_commit, is_on_master_branch, run_git
from backend.files.sync.locks import LockedFile, sim_lock_file
from backend.files.sync.sync_funcs import SAFE_COMMIT_MSG, sync_back_to_share, sync_forward_to_local
import pythoncom


@contextmanager
def SyncFowardRequestContext(dependencies: Dependencies):
    # Git-aware context manager used during API requests.
    # Ensures we're on master branch.
    # Makes a commit before and after the request to track changes.
    # Creates debug tags (success/error), and resets repo on failure.

    if not is_on_master_branch(dependencies.file_version_dir):
        raise Exception("git pointer not set to master branch at start of request")

    start_commit = None

    try:
        # Save starting state of repo
        git_commit("start of api request", dependencies.file_version_dir)
        start_commit = get_short_commit_hash(dependencies.file_version_dir)
    except Exception as e:
        print(f"[!] Git start commit failed: {e}")
        raise

    try:
        yield # User code runs here

        # If successful, make a finishing commit and create a success tag
        git_commit("finished request - success", dependencies.file_version_dir)
        create_debug_tag("success", dependencies.file_version_dir)

        # If git_commit is False, we reset back to the start commit (ephemeral changes)
        if not dependencies.git_commit:
            run_git(["reset", "--hard", start_commit], dependencies.file_version_dir)

    except Exception as e:

        if not is_on_master_branch(dependencies.file_version_dir):
            print("not on master branch")
 

        print("in SyncFowardRequestContext exception handler")

        # On exception, record a failed commit and create error tag
        git_commit("finished request - fail", dependencies.file_version_dir)

        print(f"[!] Exception occurred: {e}")
        print("[!] Creating error tag and restoring state.")

        create_debug_tag("error", dependencies.file_version_dir)

        run_git(["checkout", "master"], cwd=dependencies.file_version_dir)
        run_git(["reset", "--hard", start_commit], cwd=dependencies.file_version_dir)

        raise  # Re-raise the original exception


@contextmanager
def LockFilesContext(dependencies: Dependencies, files_not_to_lock : List[str] ):

    locked_files : List[LockedFile] = []

    with ExitStack() as stack:

        dependencies.cur.execute("select file_name, link from file_sync")
        for row in dependencies.cur.fetchall():

            (file_name, link) = (row['file_name'], row['link'])

            if file_name not in files_not_to_lock:
                print("LOCKING ", link)
                locked_files.append( stack.enter_context( sim_lock_file(link) ) ) 
                #lock all files that arent read-only, so wont get corrupted while program run

        yield locked_files # yield list of locked files - so we can access them in sync.














#compensating action --> sync back safe_commit - excluding read_only_files - to shares
#locked_files for handles for sync back in compensating action
def compensating_action(dependencies : Dependencies, safe_commit, files_not_to_sync, locked_files=None):
    try:
        print("early:", is_on_master_branch(dependencies.file_version_dir))

        # Roll back to last known safe commit
        run_git(["checkout", safe_commit], cwd=dependencies.file_version_dir)

        # Attempt compensating action to sync back (the file_version_dir which stores original share state) to share.
        sync_back_to_share(dependencies, files_not_to_sync, locked_files=locked_files)

    except Exception as compensating_exc:
        raise RuntimeError(
            "Compensating action failed. Filesystem may be corrupt."
        ) from compensating_exc

    finally:
        print("in finally dangerous")
        # Return to the master branch (with latest commit) no matter what
        run_git(["checkout", "master"], cwd=dependencies.file_version_dir)



@contextmanager
def DangerousContext( dependencies : Dependencies, files_not_to_sync_on_fail : List[str] , locked_files=None):
# this is a context manager for dangerous operations that may corrupt our shares.
#since we dont have version control in share itself , in case of exception we go to safe commit(after latest sync foward)
#locked_files for handles for sync back in compensating action

    if not is_on_master_branch(dependencies.file_version_dir):
        raise Exception("git pointer not set to master branch at start of DangerousContext")

    # Locate last successful sync foward commit. This means the share state at start.
    safe_commit = find_commit_by_message(SAFE_COMMIT_MSG , cwd=dependencies.file_version_dir)

    if not safe_commit:
        raise RuntimeError("No commit with message 'finished sync' found.")

    # Commit current state before dangerous operations
    git_commit("local before dangerous share operations", dependencies.file_version_dir)

    try:
        yield  # Execute potentially dangerous operation
    except Exception as original_exc:

        compensating_action(dependencies, safe_commit, files_not_to_sync_on_fail, locked_files=locked_files )
        # Re-raise original exception to propagate failure
        raise original_exc

