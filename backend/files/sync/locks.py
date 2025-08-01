from contextlib import contextmanager
import msvcrt
import win32con
import win32file



def is_file_locked(filepath):

    open(filepath, "r") # this should trigger exception is file is unreadable

    try:

        with open(filepath, "r+") as f:
            msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
            # try to lock a byte. this function raises error if file is locked already 
            msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1) # unlock byte if locked
        return False
    except OSError:
        return True
    

# this locks file by 
@contextmanager
def lock_file_legacy(filepath):

    with open(filepath, "r+") as f:

        try:
            msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1) #locks using mscvrt. It seems to lock for read as well as write so perfer not to use it
            yield
        finally:
            msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1) # unlock


@contextmanager
def lock_file(filepath):

    try:
    
        handle = win32file.CreateFile(
            filepath,
            win32con.GENERIC_WRITE,           # We want write access
            win32con.FILE_SHARE_READ,         # Allow others to read
            None,
            win32con.OPEN_EXISTING,
            win32con.FILE_ATTRIBUTE_NORMAL,
            None
        )
        yield

    finally:
        # Always close the handle to release the lock
        try:
            handle.Close()
        except Exception as e:
            print("Failed to close file handle:", e)



        