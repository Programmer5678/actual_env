from contextlib import contextmanager
import msvcrt
import win32con
import win32file
import win32com.client as win32
import argparse

def add_modify_password_in_place(xlsx_path, modify_password):
    excel = win32.gencache.EnsureDispatch('Excel.Application')
    excel.DisplayAlerts = False

    wb = excel.Workbooks.Open(xlsx_path, ReadOnly=False, IgnoreReadOnlyRecommended=True)
    print("ReadOnly property after open:", wb.ReadOnly)
    wb.SaveAs(xlsx_path,
              Password='',
              WriteResPassword=modify_password,
              ReadOnlyRecommended=True)
    wb.Close()
    excel.Quit()

def remove_modify_password_and_readonly(xlsx_path, modify_password):
    
    excel = win32.gencache.EnsureDispatch('Excel.Application')
    excel.DisplayAlerts = False

    wb = excel.Workbooks.Open(xlsx_path, ReadOnly=False, WriteResPassword=modify_password, IgnoreReadOnlyRecommended=True)
    print("ReadOnly property after open:", wb.ReadOnly)
    wb.SaveAs(xlsx_path,
              Password='',          # No open password
              WriteResPassword='',  # Remove modify/write-reservation password
              ReadOnlyRecommended=False)  # Disable read-only recommended
    wb.Close()
    excel.Quit()


@contextmanager
def sim_lock_file(xlsx_path):

    password =  "joebiden123"

    add_modify_password_in_place(xlsx_path, password)

    try:
        yield
    finally: 
        remove_modify_password_and_readonly(xlsx_path, password)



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
    



        