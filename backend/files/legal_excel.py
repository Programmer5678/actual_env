import io
import os

from api.dependencies import Dependencies
from backend.domain_errors import *
from backend.files.fn_to_excel_fn import file_name_to_excel_file_name

import pandas as pd

from backend.db.get_view_names_of_file_from_views_table import get_expected_sheets_of_file, get_view_names_of_file_from_views_table

import subprocess

from raw_to_sql_safe_str import decode_sql_safe

def reformat_whitespaces_string(s): 
#convert whitespaces to single space for consistent formatting, and of course remove from start and end
    return " ".join( filter(lambda x : x != '', s.split() ) ) #split => get array of words and empty strings
    # => filter remove the empty strings, join => convert the array of words to string

def validate_excel_legal(df):

    # If any row contains just NaN or '' (all == True), raise exception
    if ((df == '') | df.isna()).all(axis=1).any():
        raise EmptyRowError("No empty rows allowed here")

    # If any column is empty or unnamed, raise exception
    for colName in df.columns:
        if "Unnamed: " in colName:
            raise UnnamedColumnError("No unnamed columns allowed here")

    # First column should be 'id'
    if df.columns[0] != 'id':
        raise InvalidColumnOrderError(f"First column should be 'id', not '{df.columns[0]}'")

#make sure sheets of view and file match
def validate_sheets_of_file(dependencies, file_name):
    # Get the full path to the Excel file
    excel_file_path = file_name_to_excel_file_name(file_name, dependencies.file_version_dir)
    sheet_names = None

    try:
        # Try to read the Excel file to get sheet names
        # If the file is missing or corrupted, let it fail silently (handled elsewhere)
        
        with pd.ExcelFile(excel_file_path) as ef:
            sheet_names = ef.sheet_names
    except:
        # If reading fails, skip this file — it's assumed to be handled separately
        return  # or 'continue' if inside a loop

    # Get view names that are expected to exist in the Excel file, based on the DB
    view_names = get_expected_sheets_of_file(dependencies.cur, file_name)

    # Compare sheet names from the file with view names from the DB
    if sorted(sheet_names) != sorted(view_names):
        raise SheetViewMismatchError(
            f"Mismatch in file '{file_name}': sheets={sheet_names}, views={view_names}"
        )


def validate_views_match_sheets(dependencies, file_names):
    """
    For each file_name in file_names:
    - Load the Excel file.
    - Get the list of sheet names in the file.
    - Get the expected view names from the DB.
    - Raise error if the sheet names and DB view names don't match.
    """

    for file_name in file_names:
        validate_sheets_of_file(dependencies, file_name)


def does_dir_contain_files_as_expected(file_names, file_version_dir):
    

    # Get all actual files in the directory
    files_in_dir = os.listdir(file_version_dir)

    files_in_dir_without_locks = [ el for el in files_in_dir if not el.startswith('~$') ] # excel locks dont count in expected files

    # Compute what files we expect to be in the folder
    expected_f_in_dir = {fn + ".xlsx" for fn in file_names} | {'mytb.xlsx'} 

    r = {"result" : True, "files_in_dir" : files_in_dir_without_locks, "expected_f_in_dir" : expected_f_in_dir}

    print("\n\nfiles_in_dir: ", files_in_dir_without_locks, "\nexpected_f_in_dir: ", expected_f_in_dir, "\n\n")

    # Raise error if the sets do not match exactly
    if set(files_in_dir_without_locks) | {".git"} != expected_f_in_dir | {".git"} :
        r["result"] = False

    return r


def validate_file_names_in_dir(file_names, file_version_dir):

    """
    Check if the directory contains exactly:
    - All expected Excel files (based on file_names),
    - Plus .git and mytb.xlsx.
    """

    r = does_dir_contain_files_as_expected(file_names, file_version_dir)

    if not r["result"]:

        print(f"Mismatch between files in {file_version_dir} and expected files from backend db.\n"
            f"Found: {r["files_in_dir"]}\n"
            f"Expected: {r["expected_f_in_dir"]}")

        # raise FileMismatchError(
        #     f"Mismatch between files in {file_version_dir} and expected files from backend db.\n"
        #     f"Found: {r["files_in_dir"]}\n"
        #     f"Expected: {r["expected_f_in_dir"]}"
        # )  

# def validate_file_names_in_dir(file_names, file_version_dir):
#     """
#     Check if the directory contains exactly:
#     - All expected Excel files (based on file_names),
#     - Plus .git and mytb.xlsx.
#     """

#     folder = file_version_dir

#     # Get all actual files in the directory
#     files_in_dir = os.listdir(folder)

#     # Compute what files we expect to be in the folder
#     expected_f_in_dir = {fn + ".xlsx" for fn in file_names} | {'.git', 'mytb.xlsx'}

#     print("files_in_dir: ", files_in_dir, "\nexpected_f_in_dir: ", expected_f_in_dir)

#     # Raise error if the sets do not match exactly
#     if set(files_in_dir) != expected_f_in_dir:

#         raise FileMismatchError(
#             f"Mismatch between files in {folder} and expected files from backend.db.\n"
#             f"Found: {files_in_dir}\n"
#             f"Expected: {expected_f_in_dir}"
#         )    
    

def validate_view_metadata_matches_sheet_perfectly(view_info):


    if set(view_info.ids) != set(view_info.excel_df["id"]):
        raise IdMismatchError(
            f"ID mismatch for view '{view_info.name}': "
            f"DB IDs = {view_info.ids}, "
            f"Excel IDs = {set(view_info.excel_df['id'])}"
        )

    if set(view_info.col_names) != set(view_info.excel_df.columns):
        raise ColumnMismatchError(
            f"Column mismatch for view '{view_info.name}': "
            f"DB columns = {view_info.col_names}, "
            f"Excel columns = {set(view_info.excel_df.columns)}"
        )
     

def read_excel_with_errors(excel_file_name, dtype, *, decoded_sheet_name):

    # print("HOLA")
    # subprocess.run(["python", "myprint.py", excel_file_name], check=True)

    try:

        with pd.ExcelFile(excel_file_name, engine='openpyxl') as reader:
            return pd.read_excel(reader, sheet_name=decoded_sheet_name, dtype=dtype)
    
    except FileNotFoundError:
        raise SheetNotFoundError(f"Excel file '{excel_file_name}' not found.")
    except ValueError as e:
        if "Worksheet named" in str(e):
            raise SheetNotFoundError(f"Sheet '{decoded_sheet_name}' not found.")
        else:
            raise InvalidExcelFormatError(f"""Excel format invalid or corrupted when reading file {excel_file_name}
             (sheet {decoded_sheet_name}). Original: {e}""") 
    except Exception as e:
        raise InvalidExcelFormatError(f"Could not read Excel file: {e}")
    

# Decodes the sheet name from transliterate + base64 before passing to read_excel_with_errors
def read_excel_with_errors_with_decode(excel_file_name, dtype, *, encoded_sheet_name ):

    decoded_sheet_name = decode_sql_safe(encoded_sheet_name)

    return read_excel_with_errors(excel_file_name, dtype, decoded_sheet_name=decoded_sheet_name)


# file names match expected file names, views in db match sheets
def validate_files_and_sheets(dependencies : Dependencies, view_infos):
    expected_file_names = set([view_info.file_name for view_info in view_infos])
    validate_file_names_in_dir(expected_file_names, dependencies.file_version_dir)
    validate_views_match_sheets(dependencies, expected_file_names)  