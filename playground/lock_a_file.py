import argparse
from backend.files.sync.locks import is_file_locked, lock_file

parser = argparse.ArgumentParser(description="Lock a file using msvcrt.locking")
parser.add_argument("filepath", help="Path to the file to lock")
args = parser.parse_args()


with open( args.filepath, "wb"):

    with lock_file(args.filepath):
        print("Confirm - is_file_locked after lock_file called? ", is_file_locked(args.filepath))


        try:

            with open(args.filepath, "rb") as fsrc:
                data = fsrc.read()
            print("Confirm file is readable")

        except:
            print("File was locked also for read...")

        try:
            print("Confirm file is writable by proccess locking it")

        except:
            print("File not writable even by process locking it")

        input("Press enter to finish and unlock file")
