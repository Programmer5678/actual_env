

import errno
import os
import shutil
from urllib.request import FileHandler

from backend.domain_errors import FileCopyError, FileLockedError, FileMissingError, FilePermissionError
from backend.files.sync.locks import LockedFile
import shutil
from typing import List, Optional

# def safe_copy_file_old(src, dest):
#     """
#     Safely copies a small file using open/read/write (avoids issues with msvcrt-locked files),
#     and restores as much metadata as possible using the Python standard library.

#     Preserves:
#         - File contents
#         - Access and modified times (atime, mtime)
#         - File mode (permissions)

#     Does NOT preserve:
#         - Creation time (ctime, esp. on Windows)
#         - Ownership (uid/gid on Unix)
#         - Extended attributes (xattrs)
#         - Symlink targets (if src is a symlink)

#     Raises:
#         FileNotFoundError, PermissionError, OSError
#     """
#     try:
#         # Read the contents
#         with open(src, "rb") as fsrc:
#             data = fsrc.read()

#         # Write to the destination
#         with open(dest, "wb") as fdest:
#             fdest.write(data)

#         # Copy file mode (permissions)
#         shutil.copymode(src, dest)

#         # Copy atime and mtime
#         shutil.copystat(src, dest)

#     except FileNotFoundError as e:
#         raise FileNotFoundError(f"Source file not found: {src}. Original error: {e}") from e
#     except PermissionError as e:
#         raise PermissionError(f"Permission denied copying {src} to {dest}. Original error: {e}") from e
#     except OSError as e:
#         if e.errno == errno.EACCES:
#             raise OSError(f"File may be locked or in use: {src}. Original error: {e}") from e
#         raise OSError(f"Failed to copy file from {src} to {dest}. Original error: {e}") from e
    



# def safe_copy_file_less_old(src, dest):
#     try:
#         shutil.copy2(src, dest)

#     except FileNotFoundError:
#         raise FileMissingError(f"Source file not found: {src}")

#     except PermissionError as e:
#         # Heuristic: if file is in use (e.g., Excel lock), it might raise this too
#         if "in use" in str(e).lower() or "being used" in str(e).lower():
#             raise FileLockedError(f"File is locked or open elsewhere: {src}")
#         raise FilePermissionError(f"Permission denied for file: {src}")

#     except OSError as e:
#         if "used by another process" in str(e).lower():
#             raise FileLockedError(f"File is in use: {src}")
#         raise FileCopyError(f"General OS error copying {src} to {dest}: {e}")
    

# def safe_copy_file(src: str, dest: str, locked_files: List[LockedFile]):
#     """
#     Copy the contents of src file to dest file, using a locked file handle if available.

#     Args:
#         src: Source file path to copy from.
#         dest: Destination file path to copy to.
#         locked_files: List of LockedFile instances, each containing path and handle.
    
#     Behavior:
#         - If dest is already in locked_files, write directly to its handle.
#         - Otherwise, create/open dest in binary write mode and copy.
#     """
#     # Try to find a locked file handle for the destination
#     handle_for_locked_file = next(
#         (lf.handle for lf in locked_files if lf.path == dest),
#         None
#     )

#     # Open source file in binary mode
#     with open(src, "rb") as src_handle:
#         if handle_for_locked_file:
#             # Write directly to the locked file handle
#             shutil.copyfileobj(src_handle, handle_for_locked_file)
#         else:
#             # No locked handle; open destination in binary write mode
#             with open(dest, "wb") as dest_handle:
#                 shutil.copyfileobj(src_handle, dest_handle)








def overwrite_file(src_handle: FileHandler, dest_handle: FileHandler):

    src_handle.seek(0)
    dest_handle.seek(0)

    dest_handle.write(src_handle.read()) # Copy all content from source to destination
    dest_handle.truncate() # Remove any leftover bytes in destination
    dest_handle.flush() # Flush Python buffers to OS
    os.fsync( dest_handle.fileno() ) # Flush OS buffers to physical disk

    shutil.copystat(src_handle.name, dest_handle.name)


def _copy_file_core(src: str, dest: str, locked_files: Optional[List['LockedFile']] = None):
    """
    Core copy logic:
    - Writes to a locked handle if available.
    - Copies metadata (timestamps, permissions) in all cases.
    """
    # Check for a locked file handle for the destination
    handle_for_locked_file = next(
        (lf.handle for lf in (locked_files or []) if lf.path == dest),
        None
    )

    print("Locked files: ", locked_files)
    print(dest)

    # Open source in binary mode
    with open(src, "rb") as src_handle:

        if handle_for_locked_file:
            overwrite_file(src_handle, handle_for_locked_file)

        else:

            print("trying to write to file that is not locked ", dest )
            # No locked handle; copy file + metadata normally
            shutil.copy2(src, dest)







def safe_copy_file(src: str, dest: str, locked_files: Optional[List['LockedFile']] = None):
    """
    Safe copy wrapper with robust error handling.
    Delegates the actual copy to _copy_file_core.
    """
    try:
        _copy_file_core(src, dest, locked_files)

    except FileNotFoundError:
        raise FileMissingError(f"Source file not found: {src}")

    except PermissionError as e:
        # Heuristic: file might be locked (Excel, etc.)
        msg = str(e).lower()
        if "in use" in msg or "being used" in msg:
            raise FileLockedError(f"File is locked or open elsewhere: {src}")
        raise FilePermissionError(f"Permission denied for file: {src}")

    except OSError as e:
        msg = str(e).lower()
        if "used by another process" in msg:
            raise FileLockedError(f"File is in use: {src}")
        raise FileCopyError(f"General OS error copying {src} to {dest}: {e}")
