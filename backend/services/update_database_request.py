import pandas as pd
from pandas import DataFrame
from psycopg import sql
from api import dependencies
from backend.df.df_helpers import compare_dataframes_sorted
from backend.files.excel_git import git_commit
from backend.files.legal_excel import validate_excel_legal, validate_files, validate_sheets, validate_view_metadata_matches_sheet_perfectly
from backend.db.db_lifecycle import *
from backend.db.db_view_metadata_changes import *
from backend.db.mytb_db_update import run_query_update_row_db
from backend.df.reformat_df import *
from backend.files.dump_views_to_excel import *
from backend.domain_errors import *
from backend.files.fn_to_excel_fn import file_name_to_excel_file_name

from api.dependencies import Dependencies
from backend.view_helpers import get_all_views_from_views_table
from tests.fixtures.file_related_fixtures.sheet_classes import Sheet


# compare original_row and row to decide which columns are updated
def get_what_column_value_pairs_are_updated(original_row, row, df_columns):

    cur_id = row['id']

    f = lambda col: (col != 'id' and row[col] != original_row[col].values[0]) #theses need update of course   
    # but what about the ones with current empty value. as in deleted

    # col == 'id' --> irrelevant we don't need to set it.
    # if the col for that id doesn't exist (original_row.empty) then relevant.
    # if there is mismatch --> so need an update then relevant
    changed_cols = list(filter(f, df_columns))
    relevant_values = list(row.loc[changed_cols])

    return (changed_cols, relevant_values)

def get_original_row_with_id(cur_id, original_db_df):

    # Usage inside your function:
    original_row = original_db_df.loc[original_db_df['id'] == cur_id]

    if original_row.empty:
        raise IdNotFoundInTableError(f"id '{cur_id}' exists in Excel but not in the database table.")

    return original_row










def validate_no_double_changes(original_row, changed_cols, relevant_values, cur, cur_id):
    """
    Validates that no conflicting double changes exist in the DB for the given row update.
    Raises DoubleChangeError if a conflicting update is found.
    """
    for col, new_val in zip(changed_cols, relevant_values):
        cur.execute(
            sql.SQL("SELECT {col_name} FROM mytb WHERE id = %s")
                .format(col_name=sql.Identifier(col)),
            (cur_id,)
        )

        current_val_in_db = cur.fetchone()[0]
        original_val = original_row[col].values[0]

        if (
            new_val != current_val_in_db and
            new_val != original_val and
            current_val_in_db != original_val
        ):
            raise DoubleChangeError(
                f"""Double change detected for id={cur_id}, column={col}: 
                original='{original_val}', DB='{current_val_in_db}', attempted update='{new_val}'"""
            )

def update_database_based_on_df(original_db_df, df, cur):
    """
    For each row in df:
    - Check which columns were modified
    - Validate against double changes
    - Apply changes to the database
    """
    for _, row in df.iterrows():
        cur_id = row['id']
        original_row = get_original_row_with_id(cur_id, original_db_df)

        changed_cols, relevant_values = get_what_column_value_pairs_are_updated( #check if excel sheet changes table col
            #, not if the sheet should change in this column in this request
            original_row, row, df.columns
        )

        print("\n\n\nChanged cols:\n\n\n", changed_cols)

        if not changed_cols:
            continue

        validate_no_double_changes(original_row, changed_cols, relevant_values, cur, cur_id)
        run_query_update_row_db(cur, changed_cols, relevant_values, cur_id)



def update_database_based_on_excel_one_view(original_db_df, cur, view_info):

    view_info.extract_df_from_excel_then_validate()
    update_database_based_on_df(original_db_df, view_info.excel_df, cur)


def update_database_based_on_all_excels(original_db_df, cur, view_infos):


    for view_info in view_infos:
        # print(view_name)
        update_database_based_on_excel_one_view(original_db_df, cur, view_info)






def update_database_real(dependencies : Dependencies):


    dependencies.cur.execute("select * from mytb") 
    original_db_df = get_view_from_db(dependencies.cur, "mytb")

    view_infos =  get_all_views_from_views_table(dependencies )

    # we need EVERYTHING from the views table anyways because we gotta validate...
    
    file_names = set([view_info.file_name for view_info in view_infos])
    validate_files(file_names, dependencies.file_version_dir)
    validate_sheets(dependencies, file_names)  

    update_database_based_on_all_excels(original_db_df, dependencies.cur, view_infos)


    modified_files = set()
    for vi in view_infos:
        old_view_df = vi.excel_df
        # new_view_df = Sheet(vi, new_db_df).sheet_df 
        # new_db_df = get_view_from_db(dependencies.cur, "mytb")
        new_view_df = get_view_from_db(dependencies.cur, vi.name)


        if ( not compare_dataframes_sorted(old_view_df, new_view_df ) ):
            modified_files.add( vi.file_name )

    # print("modified_files: ",  modified_files )

    dump_views_and_table(dependencies, modified_files)





































































from backend.files.fn_to_excel_fn import file_name_to_excel_file_name 
import shutil
import subprocess
from contextlib import contextmanager
import datetime

def remove_non_git_files(dir_path):
    # Loops through files in the given directory, and removes them if they're not part of git (i.e., not `.git`)
    for entry in os.listdir(dir_path):
        full_path = os.path.join(dir_path, entry)
        if os.path.isfile(full_path) and not entry.endswith('.git'):
            os.remove(full_path)


def run_git(args, cwd):
    # Runs a git command with: error checking (check=True),
    # captures stdout/stderr instead of printing (capture_output=True),
    # and decodes output as text instead of bytes (text=True)
    return subprocess.run(["git"] + args, cwd=cwd, check=True, capture_output=True, text=True)


def get_short_commit_hash(cwd):
    # Gets the short hash of the current HEAD commit in the given repo directory
    return run_git(["rev-parse", "--short", "HEAD"], cwd=cwd).stdout.strip()


def create_debug_tag(tag_prefix, cwd):
    # Creates a debug tag in the format: debug/{prefix}/{timestamp}
    # Timestamp is formatted as YYYYMMDD_HHMMSS
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    tag_name = f"debug/{tag_prefix}/{timestamp}"
    run_git(["tag", tag_name], cwd)
    return tag_name


def git_commit(msg, file_version_dir):
    # Stages all changes (`git add .`) and commits with a message.
    # `--allow-empty` allows commits even if there are no changes (useful for marking checkpoints).
    run_git(["add", "."], cwd=file_version_dir)
    run_git(["commit", "--allow-empty", "-m", msg], cwd=file_version_dir)


def is_on_master_branch(cwd):
    # Returns True if current branch is 'master'
    # Uses `--abbrev-ref` to get branch name instead of full ref
    return run_git(["rev-parse", "--abbrev-ref", "HEAD"], cwd=cwd).stdout.strip() == "master"


@contextmanager
def GitRequestContext(dependencies: Dependencies):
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
        yield  # User code runs here

        # If successful, make a finishing commit and create a success tag
        git_commit("finished request - success", dependencies.file_version_dir)
        create_debug_tag("success", dependencies.file_version_dir)

        # If git_commit is False, we reset back to the start commit (ephemeral changes)
        if not dependencies.git_commit:
            run_git(["reset", "--hard", start_commit], dependencies.file_version_dir)
            sync_back_to_share(dependencies)

    except Exception as e:

        if not is_on_master_branch(dependencies.file_version_dir):
            print("not on master branch")
 

        print("in GitRequestContext exception handler")

        # On exception, record a failed commit and create error tag
        git_commit("finished request - fail", dependencies.file_version_dir)

        print(f"[!] Exception occurred: {e}")
        print("[!] Creating error tag and restoring state.")

        create_debug_tag("error", dependencies.file_version_dir)

        run_git(["checkout", "master"], cwd=dependencies.file_version_dir)
        run_git(["reset", "--hard", start_commit], cwd=dependencies.file_version_dir)

        raise  # Re-raise the original exception


def safe_copy_file(src, dest):
    # Attempts to copy a file, raising custom errors for:
    # - missing source
    # - locked/open files (used by another process)
    # - permissions
    try:
        shutil.copy2(src, dest)

    except FileNotFoundError as e:
        raise FileMissingError(f"Source file not found: {src}. Original error: {e}")

    except PermissionError as e:
        msg = str(e).lower()
        if "in use" in msg or "being used" in msg:
            raise FileLockedError(f"File is locked or open elsewhere: {src}. Original error: {e}")
        raise FilePermissionError(f"Permission denied for file: {src}. Original error: {e}")

    except OSError as e:
        msg = str(e).lower()
        if "used by another process" in msg:
            raise FileLockedError(f"File is in use: {src}. Original error: {e}")
        raise FileCopyError(f"General OS error copying {src} to {dest}. Original error: {e}")


def sync_foward_to_local(dependencies: Dependencies):
    # Syncs files from the shared location to `file_version_dir` based on entries in `file_sync` SQL table.
    
    remove_non_git_files(dependencies.file_version_dir)

    dependencies.cur.execute("select file_name, link from file_sync")
    for (file_name, link) in list(dependencies.cur.fetchall()):
        dest = file_name_to_excel_file_name(file_name, dependencies.file_version_dir)
        safe_copy_file(link, dest)

    # commit to mark sync completed. useful when we want to sync back in case of errors(to preserve the share files state)
    git_commit("finished sync foward to local based on file_sync table from files in share to file_version_dir directory", dependencies.file_version_dir)


# we git diff with hash after sync to file_version_dir completed and at current state . see which files were actually changed. 
# and sync in other direction
def sync_back_to_share(dependencies: Dependencies):

    dependencies.cur.execute("select file_name, link from file_sync")
    for (file_name, link) in list(dependencies.cur.fetchall()):
        src = file_name_to_excel_file_name(file_name, dependencies.file_version_dir)
        safe_copy_file(src, link)

    


def find_commit_by_message(message, cwd):
    result = run_git(
        ["log", "--grep", message, "--format=%H", "-n", "1"], cwd=cwd
    ).stdout.strip()

    if not result:
        raise Exception(f"no commit message {message} found")

    return result








@contextmanager
def DangerousContext( dependencies : Dependencies):

    if not is_on_master_branch(dependencies.file_version_dir):
        raise Exception("git pointer not set to master branch at start of DangerousContext")

    # Commit current state before dangerous operations
    git_commit("local before dangerous share operations", dependencies.file_version_dir)

    try:
        yield  # Execute potentially dangerous operation
    except Exception as original_exc:

        try:
            # Locate last successful sync foward commit. This means the share state at start.
            safe_commit = find_commit_by_message("finished sync foward to local based on file_sync table from files in share to file_version_dir directory"
                                                 , cwd=dependencies.file_version_dir)
            
            print("early: ", is_on_master_branch(dependencies.file_version_dir))
            
            if not safe_commit:
                raise RuntimeError("No commit with message 'finished sync' found.")
            
            # Roll back to last known safe commit
            run_git(["checkout", safe_commit], cwd=dependencies.file_version_dir)

            # Attempt compensating action to sync back(the file_version_dir which stores original share state) to share.
            sync_back_to_share(dependencies)

        except Exception as compensating_exc:
            raise RuntimeError(
                f"Compensating action failed. Filesystem may be corrupt. "
            ) from compensating_exc
        finally:
            print("in finally dangerous")
            # Return to the master branch (with latest commit) no matter what
            run_git(["checkout", "master"], cwd=dependencies.file_version_dir)



        # Re-raise original exception to propagate failure
        raise original_exc















def update_database(dependencies : Dependencies):

    # Uses GitRequestContext to wrap changes in git commits (with rollback/debugging support).
    with GitRequestContext(dependencies):
        sync_foward_to_local(dependencies)

        update_database_real(dependencies)

        with DangerousContext(dependencies):
            sync_back_to_share(dependencies)

        
# def update_database(dependencies : Dependencies):  
#     execute_func_that_accesses_db( lambda cur: update_database_inner(cur, file_version_dir), dependencies.db_name)


# update_database("file_version_dir")