from domain_errors import *
import os
from fn_to_excel_fn import file_name_to_excel_file_name
from handle_views import get_ids_from_view, get_view_columns

def reformat_spaces_string(s): 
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
            raise EmptyColumnError("No empty columns allowed here")

    # First column should be 'id'
    if df.columns[0] != 'id':
        raise InvalidColumnOrderError(f"First column should be 'id', not '{df.columns[0]}'")


def validate_sheets(cur, file_names):
    """
    For each file_name in file_names:
    - Load the Excel file.
    - Get the list of sheet names in the file.
    - Get the expected view names from the DB.
    - Raise error if the sheet names and DB view names don't match.
    """

    for file_name in file_names:
        # Get the full path to the Excel file
        excel_file_path = file_name_to_excel_file_name(file_name)

        try:
            # Try to read the Excel file to get sheet names
            # If the file is missing or corrupted, let it fail silently (handled elsewhere)
            sheet_names = pd.ExcelFile(excel_file_path).sheet_names
        except:
            # If reading fails, skip this file — it's assumed to be handled separately
            continue

        # Get view names that are expected to exist in the Excel file, based on the DB
        cur.execute("SELECT name FROM views WHERE file_name = %s;", (file_name,))
        view_names = [row[0] for row in cur.fetchall()]  # extract from tuples

        # Compare sheet names from the file with view names from the DB
        if sorted(sheet_names) != sorted(view_names):
            raise SheetViewMismatchError(
                f"Mismatch in file '{file_name}': sheets={sheet_names}, views={view_names}"
            )

def validate_files(file_names):
    """
    Check if the directory contains exactly:
    - All expected Excel files (based on file_names),
    - Plus .git and mytb.xlsx.
    """

    folder = 'file_version_dir'

    # Get all actual files in the directory
    files_in_dir = os.listdir(folder)

    # Compute what files we expect to be in the folder
    expected_f_in_dir = {fn + ".xlsx" for fn in file_names} | {'.git', 'mytb.xlsx'}

    # Raise error if the sets do not match exactly
    if set(files_in_dir) != expected_f_in_dir:
        raise FileMismatchError(
            f"Mismatch between files in {folder} and expected files from DB.\n"
            f"Found: {files_in_dir}\n"
            f"Expected: {expected_f_in_dir}"
        )


def validate_view_matches_sheet_perfectly(cur, view_name, df):

    if set(get_ids_from_view(cur, view_name)) != set(df["id"]):
        raise IdMismatchError(
            f"ID mismatch for view '{view_name}': "
            f"DB IDs = {get_ids_from_view(cur, view_name)}, "
            f"Excel IDs = {set(df['id'])}"
        )

    print("siuuu ", get_view_columns(cur, view_name), df.columns)

    if set(get_view_columns(cur, view_name)) != set(df.columns):
        raise ColumnMismatchError(
            f"Column mismatch for view '{view_name}': "
            f"DB columns = {get_view_columns(cur, view_name)}, "
            f"Excel columns = {set(df.columns)}"
        )