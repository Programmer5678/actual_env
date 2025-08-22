from contextlib import contextmanager
from api.dependencies import Dependencies
from backend.files.sync.sync_contexts import DangerousContext, LockFilesContext, SyncFowardRequestContext
from backend.files.sync.sync_funcs import sync_back_to_share, sync_forward_to_local



#this iscontext used for any api request. if dependencies says sync -  should be true unless testing or debugging
# we enter a sync foward request context 
# we lock the files that arent readonly using portallocker context. we yield the read only files
# (in file_version_dir --> read onyl because the actual file in share is read-only) - so we make sure not to write to them.
# then we sync back in dangerous context --> so if fails reverts to previous git version and restores original folder with sync back
@contextmanager
def request_context(dependencies : Dependencies):

    if not dependencies.sync_share_local: #if shouldnt sync, for example in tests, we yield immediately.
        #read_only_files becomes obselete as we dont sync back to share 
        yield []

    else:
        # Uses SyncFowardRequestContext to wrap changes in git commits (with rollback/debugging support).
        with SyncFowardRequestContext(dependencies) :

            read_only_files = sync_forward_to_local(dependencies)

            # #this locks files we may modify(files that arent read only)
            with LockFilesContext(dependencies, files_not_to_lock=read_only_files) as locked_files:
                print("Locked: ", locked_files)
                yield read_only_files

                with DangerousContext(dependencies, files_not_to_sync_on_fail=read_only_files, locked_files=locked_files):
                    sync_back_to_share(dependencies, files_not_to_sync=read_only_files, locked_files=locked_files)
                