import win32com.client as win32
import argparse
from backend.files.sync.locks import is_file_locked, lock_file


def add_modify_password_in_place(xlsx_path, modify_password):
    excel = win32.gencache.EnsureDispatch('Excel.Application')
    excel.DisplayAlerts = False

    wb = excel.Workbooks.Open(xlsx_path)
    wb.SaveAs(xlsx_path,
              Password='',
              WriteResPassword=modify_password,
              ReadOnlyRecommended=True)
    wb.Close()
    excel.Quit()

parser = argparse.ArgumentParser(description="Lock a file using msvcrt.locking")
parser.add_argument("filepath", help="Path to the file to lock")
args = parser.parse_args()
xlsx_path = args.filepath
add_modify_password_in_place(xlsx_path, "password")