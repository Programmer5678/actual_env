import win32com.client as win32
import argparse
from backend.files.sync.locks import add_modify_password_in_place, remove_modify_password_and_readonly, sim_lock_file

def main():
    parser = argparse.ArgumentParser(description="Test Excel file lock simulation")
    parser.add_argument("xlsx_path", help="Path to the Excel file to lock")
    args = parser.parse_args()

    # print(f"Locking file {args.xlsx_path} with modify password...")

    # password = "joebiden123"
    # add_modify_password_in_place(args.xlsx_path, password)
    # print("locked easy")
    # remove_modify_password_and_readonly(args.xlsx_path, password)

    with sim_lock_file(args.xlsx_path):
        input("File is locked. Try editing it now. Press Enter to unlock...")

    print("File unlocked. Done.")

main()