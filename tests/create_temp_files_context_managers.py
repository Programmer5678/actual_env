from contextlib import ExitStack, contextmanager
from typing import List
import pandas as pd

from tests.fixtures.file_related_fixtures.sheet_classes import ExcelSheetBundle, Sheet
import os

# Context manager to safely create a temporary file for testing
@contextmanager
def create_temp_file(file_name, file_version_dir_tests):
    fileObject = None
    file_path = file_version_dir_tests + "/" + file_name

    # Prevent accidental overwrite of existing test files
    if os.path.exists(file_path):
        raise Exception("pytest - trying to create file that already exists")

    try:
        # Open file for writing (even if empty) and yield its path
        fileObject = open(file_path, "w")


        fileObject.close()  # Immediately close it to allow external write (e.g., by pandas)
        yield file_path
    finally:
        # Ensure the file is closed before cleanup
        if fileObject and not fileObject.closed:
            fileObject.close()

        # Remove the file after the test
        if os.path.exists(file_path):
            pass
            # os.remove(file_path)

        

@contextmanager
def create_temp_excel_based_on_sheets(sheets: List[Sheet], file_name, file_version_dir_tests):
    """
    Context manager that creates a temporary Excel file containing multiple sheets.
    
    Args:
        sheets (List[Sheet]): List of Sheet objects, each containing a DataFrame and view metadata.
        file_name (str): Base name for the generated Excel file (without extension).
        file_version_dir_tests: Directory path to create the file in (used by create_temp_file()).

    Yields:
        Dict[str, List[Sheet]]: A dictionary mapping the file name to the list of sheets.
                                Useful for test verification, though not required if unused.
    """

    # Create a temporary file with .xlsx extension in the specified directory
    with create_temp_file(file_version_dir_tests=file_version_dir_tests, file_name=file_name + ".xlsx") as file_path:


        # Open a pandas ExcelWriter to write multiple sheets into the Excel file
        with pd.ExcelWriter(file_path, engine='openpyxl', mode='w') as writer:

            print(f"at this point file {file_path} should have been created")

            for s in sheets:
                # Write each sheet's DataFrame to its corresponding sheet name in the Excel file
                s.sheet_df.to_excel(writer, sheet_name=s.view_info.name, index=False)

        yield 



# autouse because all tests need this mytb_excel created for sure.
@contextmanager
def create_mytb_excel_file(mytb_df, dir_path):

    FNAME = "mytb"

    with create_temp_file(file_version_dir_tests=dir_path, file_name=FNAME+".xlsx") as file_path:

        with pd.ExcelWriter(file_path, engine='openpyxl', mode='w') as writer:
            mytb_df.to_excel(writer, index=False)

        yield


@contextmanager
def create_lock_temp_excel_file( dir_path ): # simulates creating lock file. should be ignored.
    with create_temp_file(file_version_dir_tests=dir_path, file_name="~$blah.xlsx") as file_path:
        yield


@contextmanager
def create_temp_excel_files_based_on_all_sheets(all_sheets: ExcelSheetBundle,  dir_path, mytb_df):
    """
    Context manager that creates multiple Excel files from an ExcelSheetBundle.
    
    Uses ExitStack to dynamically manage multiple context managers for each file being created.

    Args:
        all_sheets (ExcelSheetBundle): Object that provides access to multiple files and their sheets.
        file_version_dir_tests: Directory path to create the files in (used by create_temp_file()).

    Yields:
        None: This context is for side effects only (file creation); does not yield any value.
    """

    # Get all unique file names from the ExcelSheetBundle
    file_names = all_sheets.get_all_file_names()

    # ExitStack allows dynamic entering and clean exit of multiple context managers
    with ExitStack() as stack:

        # add mytb excel as part of context.
        stack.enter_context(
            create_mytb_excel_file(mytb_df, dir_path)
        )

        # add creating a lock file to part of context
        stack.enter_context(
            create_lock_temp_excel_file(dir_path)
        )

        for file_name in file_names:
            # Get all sheets belonging to the current file
            sheets = all_sheets.get_sheets_of_file(file_name)

            # Enter a context manager that creates the Excel file for this set of sheets
            stack.enter_context(
                create_temp_excel_based_on_sheets(sheets, file_name, dir_path)
            )


        # Yield control back to the caller (no value yielded, just managing the context)
        yield

























