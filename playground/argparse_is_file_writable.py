import argparse
import sys

def my_write(path):
    try:
        with open(path, "a", encoding="utf-8") as f:
            f.write("test\n")
        print(f"[OK] Successfully wrote to: {path}")
        return True
    except Exception as e:
        print(f"[FAIL] Could not write to: {path}")
        print(f"Reason: {e}")
        return False

def main():
    parser = argparse.ArgumentParser(
        description="Check if a file is writable."
    )
    parser.add_argument(
        "file",
        help="Path to the file you want to test."
    )
    args = parser.parse_args()

    success = my_write(args.file)
    sys.exit(0 if success else 1)

main()












