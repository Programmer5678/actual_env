import os
import shutil
from typing import List
from api.dependencies import Dependencies
from backend.files.excel_git import git_commit, remove_non_git_files
from backend.files.file_helpers import safe_copy_file
from backend.files.fn_to_excel_fn import file_name_to_excel_file_name
from backend.files.sync.locks import is_file_locked

SAFE_COMMIT_MSG = "finished sync foward to local based on file_sync table from files in share to file_version_dir directory"

def sync_forward_to_local(dependencies: Dependencies):
    # Syncs files from the shared location to `file_version_dir` based on entries in `file_sync` SQL table.
    
    remove_non_git_files(dependencies.file_version_dir)

    dependencies.cur.execute("select file_name, link from file_sync")
    file_sync_pairings = list(dependencies.cur.fetchall())

    read_only_files = []

    print("file sync pairings ",  file_sync_pairings)

    for el in file_sync_pairings:

        [file_name, link] = list(el.values())

        try: 
            open(link, "r")
        except Exception as e:
            raise type(e)(f"Sync foward share to local error. could not read file f{link}: {e}") from e

        if is_file_locked(link):
            read_only_files.append( file_name ) # track read-only files and make sure they are not modified....


        dest = file_name_to_excel_file_name(file_name, dependencies.file_version_dir)
        safe_copy_file(link, dest)

        print(f"should be copying from {link} to {dest}")
    

    # commit to mark sync completed. useful when we want to sync back in case of errors(to preserve the share files state)
    git_commit(SAFE_COMMIT_MSG, dependencies.file_version_dir)
    

    return read_only_files


# we git diff with hash after sync to file_version_dir completed and at current state . see which files were actually changed. 
# and sync in other direction
# Ignore files in files_not_to_sync. they arent synced back, likely because they are read-only
def sync_back_to_share(dependencies: Dependencies, files_not_to_sync : List[str], locked_files=None):

    print("In sync back: ", locked_files)

    dependencies.cur.execute("select file_name, link from file_sync")

    # print( "before sync back - ", os.listdir(dependencies.file_version_dir) )

    for row in list(dependencies.cur.fetchall()):

        (file_name, link) = (row['file_name'], row['link'])

        if file_name not in files_not_to_sync:
            src = file_name_to_excel_file_name(file_name, dependencies.file_version_dir)

            safe_copy_file(src, link, locked_files=locked_files) #copy from source to link. reusing lock handle if necassery

                
            
