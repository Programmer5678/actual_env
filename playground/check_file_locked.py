import argparse
from backend.files.sync.locks import is_file_locked, lock_file

parser = argparse.ArgumentParser(description="Check if file is locked")
parser.add_argument("filepath", help="Path to the file ")

args = parser.parse_args()

print( "Is file locked(mscvrt check): ", is_file_locked(args.filepath) )

try:

    with open(args.filepath, "rb") as fsrc:
        data = fsrc.read()
    print("file is readable")

except:
    print("File is locked also for read...")


