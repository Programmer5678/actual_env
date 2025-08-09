import argparse
import portalocker
import sys

def test_lock(file_path):
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            print(f"Trying to acquire exclusive lock on '{file_path}'...")
            portalocker.lock(f, portalocker.LOCK_EX)
            print("Lock acquired!")

            input("Press Enter to test writing with SECOND handle...")

            try:
                with open(file_path, 'a', encoding='utf-8') as f2:
                    f2.write("Testing write from second handle.\n")
                    f2.flush()
                print("Write with second handle succeeded.")
            except Exception as e:
                print(f"Write with second handle failed as expected: {e}")

            input("Press Enter to release lock and finish...")
            portalocker.unlock(f)
            print("Lock released.")
        return True
    except Exception as e:
        print(f"Failed to lock/write to the file: {e}")
        return False

def main():
    parser = argparse.ArgumentParser(description="Test portalocker exclusive file locking.")
    parser.add_argument('file', help='File path to lock and write to.')
    args = parser.parse_args()

    success = test_lock(args.file)
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
