

import errno
import shutil

from backend.domain_errors import FileCopyError, FileLockedError, FileMissingError, FilePermissionError


def safe_copy_file_old(src, dest):
    """
    Safely copies a small file using open/read/write (avoids issues with msvcrt-locked files),
    and restores as much metadata as possible using the Python standard library.

    Preserves:
        - File contents
        - Access and modified times (atime, mtime)
        - File mode (permissions)

    Does NOT preserve:
        - Creation time (ctime, esp. on Windows)
        - Ownership (uid/gid on Unix)
        - Extended attributes (xattrs)
        - Symlink targets (if src is a symlink)

    Raises:
        FileNotFoundError, PermissionError, OSError
    """
    try:
        # Read the contents
        with open(src, "rb") as fsrc:
            data = fsrc.read()

        # Write to the destination
        with open(dest, "wb") as fdest:
            fdest.write(data)

        # Copy file mode (permissions)
        shutil.copymode(src, dest)

        # Copy atime and mtime
        shutil.copystat(src, dest)

    except FileNotFoundError as e:
        raise FileNotFoundError(f"Source file not found: {src}. Original error: {e}") from e
    except PermissionError as e:
        raise PermissionError(f"Permission denied copying {src} to {dest}. Original error: {e}") from e
    except OSError as e:
        if e.errno == errno.EACCES:
            raise OSError(f"File may be locked or in use: {src}. Original error: {e}") from e
        raise OSError(f"Failed to copy file from {src} to {dest}. Original error: {e}") from e
    

def safe_copy_file(src, dest):
    try:
        shutil.copy2(src, dest)

    except FileNotFoundError:
        raise FileMissingError(f"Source file not found: {src}")

    except PermissionError as e:
        # Heuristic: if file is in use (e.g., Excel lock), it might raise this too
        if "in use" in str(e).lower() or "being used" in str(e).lower():
            raise FileLockedError(f"File is locked or open elsewhere: {src}")
        raise FilePermissionError(f"Permission denied for file: {src}")

    except OSError as e:
        if "used by another process" in str(e).lower():
            raise FileLockedError(f"File is in use: {src}")
        raise FileCopyError(f"General OS error copying {src} to {dest}: {e}")