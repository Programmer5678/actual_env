import argparse

parser = argparse.ArgumentParser(description="Lock a file using msvcrt.locking")
parser.add_argument("filepath", help="Path to the file to lock")
args = parser.parse_args()

with open(args.filepath, "r+"):
    input("Enter to unlock the file")