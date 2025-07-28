import argparse
import win32con
import win32file
import pywintypes

parser = argparse.ArgumentParser(description="py32 lock")
parser.add_argument("filepath", help="Path to the file ")

args = parser.parse_args()

# Path to the file you want to lock
file_path = args.filepath

try:
    handle = win32file.CreateFile(
        file_path,
        win32con.GENERIC_WRITE,           # We want write access
        win32con.FILE_SHARE_READ,         # Allow others to read
        None,
        win32con.OPEN_EXISTING,
        win32con.FILE_ATTRIBUTE_NORMAL,
        None
    )

    print("File locked for writing (others can still read).")
    input("Press Enter to release lock...")

finally:
    # Always close the handle to release the lock
    try:
        handle.Close()
    except Exception as e:
        print("Failed to close file handle:", e)
