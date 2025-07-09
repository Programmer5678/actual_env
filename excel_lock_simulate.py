import time
import msvcrt

file_path = "file_version_dir/myfile.xlsx"
f = open(file_path, "r+")
msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)  # Lock 1 byte

print(f"Locked file {file_path}")

try:
    time.sleep(60000)
finally:
    msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1)
    f.close()