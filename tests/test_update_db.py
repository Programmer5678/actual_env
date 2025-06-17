from fastapi import status                      # Used in response.status_code == status.HTTP_204_NO_CONTENT
import pytest                                   # Used for the `@pytest.mark.parametrize` decorators (even if commented)
from legal_excel import does_dir_contain_files_as_expected  # Used in assert_directory_files_match
from fn_to_excel_fn import file_name_to_excel_file_name     # Used indirectly via assertions down the call chain
from get_view_names_of_file_from_views_table import get_view_names_of_file_from_views_table  # Referenced (though commented out)

from tests.test_function_helpers.db_consistent import assert_db_consistent
from tests.test_function_helpers.excels_match_sheet_fixtures import assert_match_sheet_fixtures_files
from tests.test_function_helpers.db_matches_sheet_fixtures import assert_match_sheet_fixtures_db
from contextlib import ExitStack, contextmanager
from tests.file_related_fixtures.sheet_fixtures import ExcelSheetBundle, Sheet
from typing import List
from .common_fixtures import create_file
import pandas as pd
import subprocess

import copy

from tests.changes_from_default_excels import ExpectedChangesInExcelsAfterUpdateDB, AllChangesFromDefaultExcels, ChangeFromDefaultExcel

import sys
import os

import time


@contextmanager
def create_excel_based_on_sheets(sheets: List[Sheet], file_name, file_version_dir_tests):
    """
    Context manager that creates a temporary Excel file containing multiple sheets.
    
    Args:
        sheets (List[Sheet]): List of Sheet objects, each containing a DataFrame and view metadata.
        file_name (str): Base name for the generated Excel file (without extension).
        file_version_dir_tests: Directory path to create the file in (used by create_file()).

    Yields:
        Dict[str, List[Sheet]]: A dictionary mapping the file name to the list of sheets.
                                Useful for test verification, though not required if unused.
    """

    # Create a temporary file with .xlsx extension in the specified directory
    with create_file(file_version_dir_tests=file_version_dir_tests, file_name=file_name + ".xlsx") as file_path:

        # Open a pandas ExcelWriter to write multiple sheets into the Excel file
        with pd.ExcelWriter(file_path, engine='openpyxl', mode='w') as writer:
            for s in sheets:
                # Write each sheet's DataFrame to its corresponding sheet name in the Excel file
                s.sheet_df.to_excel(writer, sheet_name=s.view_info.name, index=False)

        yield 



@contextmanager
def create_excel_files_based_on_all_sheets(all_sheets: ExcelSheetBundle, file_version_dir_tests):
    """
    Context manager that creates multiple Excel files from an ExcelSheetBundle.
    
    Uses ExitStack to dynamically manage multiple context managers for each file being created.

    Args:
        all_sheets (ExcelSheetBundle): Object that provides access to multiple files and their sheets.
        file_version_dir_tests: Directory path to create the files in (used by create_file()).

    Yields:
        None: This context is for side effects only (file creation); does not yield any value.
    """

    # Get all unique file names from the ExcelSheetBundle
    file_names = all_sheets.get_all_file_names()

    # ExitStack allows dynamic entering and clean exit of multiple context managers
    with ExitStack() as stack:
        for file_name in file_names:
            # Get all sheets belonging to the current file
            sheets = all_sheets.get_sheets_of_file(file_name)

            # Enter a context manager that creates the Excel file for this set of sheets
            stack.enter_context(
                create_excel_based_on_sheets(sheets, file_name, file_version_dir_tests)
            )

        # Yield control back to the caller (no value yielded, just managing the context)
        yield



# def test_fun(all_sheets_fixture):

#     x = ExpectedChangesInExcelsAfterUpdateDB( AllChangesFromDefaultExcels( 
#         { 
#             ChangeFromDefaultExcel(id=1, col_name="col5", sheet_name="view1", cell_value="CHANGE"),
#             ChangeFromDefaultExcel(id=1, col_name="col1", sheet_name="view3", cell_value="CHANGE2"),
#         }
#      ) )

#     # remember to copy.deepcopy!
#     all_sheets_fixture.implement_changes(x)
#     print("\n")
#     [print("name: ", sheet.view_info.name) or print(sheet.sheet_df) for sheet in all_sheets_fixture.get_all_sheets() ] 

#     print( x.__dict__ )





















@contextmanager
def mute_stdout():
    saved_stdout = sys.stdout
    sys.stdout = open(os.devnull, 'w')
    try:
        yield
    finally:
        sys.stdout.close()
        sys.stdout = saved_stdout



@pytest.mark.parametrize("changes_from_default",
[ 
    AllChangesFromDefaultExcels({}),
     # No changes at all. the sheets are the default 
    # vanilla sheet_view1_file1, sheet_view2_file1, sheet_view3_file2, sheet_view4_file3 
    # - so the files exact same as db --> so simulate no changes sinse last update_db()

    # AllChangesFromDefaultExcels( #changing a cell only visible in one view. The simplest of changes
    #     { 
    #         ChangeFromDefaultExcel(id=1, col_name="col5", sheet_name="view1", cell_value="CHANGE")
    #     }
    # ) ,

    # AllChangesFromDefaultExcels( #changing same cell multiple sheets of same file - view1 and view2 of file1
    #     { 
    #         ChangeFromDefaultExcel(id=1, col_name="col1", sheet_name="view1", cell_value="CHANGE"),
    #         ChangeFromDefaultExcel(id=1, col_name="col1", sheet_name="view2", cell_value="CHANGE"), 
    #     }
    # ),

    # AllChangesFromDefaultExcels( #changing same cell multiple sheets of same file - view1 of file1, view2 of file1
    #     { 
    #         ChangeFromDefaultExcel(id=1, col_name="col1", sheet_name="view1", cell_value="CHANGE"),
    #         ChangeFromDefaultExcel(id=1, col_name="col1", sheet_name="view2", cell_value="CHANGE"), 
    #     }
    # ),

    # AllChangesFromDefaultExcels( #changing same cell everywhere
    #     { 
    #         ChangeFromDefaultExcel(id=1, col_name="col1", sheet_name="view1", cell_value="CHANGE"),
    #         ChangeFromDefaultExcel(id=1, col_name="col1", sheet_name="view2", cell_value="CHANGE"),
    #         ChangeFromDefaultExcel(id=1, col_name="col1", sheet_name="view3", cell_value="CHANGE"), 
    #     }
    # ),

    # AllChangesFromDefaultExcels( #changing multiple cells at same time
    #     { 
    #         ChangeFromDefaultExcel(id=1, col_name="col5", sheet_name="view1", cell_value="CHANGE"),
    #         ChangeFromDefaultExcel(id=1, col_name="col1", sheet_name="view3", cell_value="CHANGE"), 
    #     }
    # ),


    # AllChangesFromDefaultExcels( #changing to hebrew
    #     { 
    #         ChangeFromDefaultExcel(id=1, col_name="col1", sheet_name="view3", cell_value="שינוי"),
    #     }
    # ),

    # AllChangesFromDefaultExcels( #changing to blank (i.e deleting a cell)
    #     { 
    #         ChangeFromDefaultExcel(id=1, col_name="col1", sheet_name="view3", cell_value=""),
    #     }
    # ),

    # AllChangesFromDefaultExcels( #changing from blank to 'CHANGE'
    #     { 
    #         ChangeFromDefaultExcel(id=4, col_name="col5", sheet_name="view1", cell_value="CHANGE"),
    #     }
    # ),


    # # extra spaces in cell - should be consistent and return success
    # AllChangesFromDefaultExcels(
    #     { 
    #         ChangeFromDefaultExcel(id=1, col_name="col1", sheet_name="view1", cell_value="    CHANGE  "),
    #         ChangeFromDefaultExcel(id=1, col_name="col1", sheet_name="view2", cell_value="CHANGE"),
    #     }
    # ),




    # #inconsistent changes - 409 conflict http !
    # AllChangesFromDefaultExcels( 
    #     { 
    #         ChangeFromDefaultExcel(id=1, col_name="col1", sheet_name="view1", cell_value="CHANGE"),
    #         ChangeFromDefaultExcel(id=1, col_name="col1", sheet_name="view3", cell_value="שינוי"),
    #     }
    # ),

    # #inconsistent changes - 409 conflict http ! + change everywhere 
    # AllChangesFromDefaultExcels( 
    #     { 
    #         ChangeFromDefaultExcel(id=1, col_name="col1", sheet_name="view1", cell_value="CHANGE"),
    #         ChangeFromDefaultExcel(id=1, col_name="col1", sheet_name="view2", cell_value="CHANGE"),
    #         ChangeFromDefaultExcel(id=1, col_name="col1", sheet_name="view3", cell_value="שינוי"),
    #     }
    # ),

    # #inconsistent changes - 409 conflict http ! + change everywhere + change to blank - delete cell 
    # AllChangesFromDefaultExcels( 
    #     { 
    #         ChangeFromDefaultExcel(id=1, col_name="col1", sheet_name="view1", cell_value="CHANGE"),
    #         ChangeFromDefaultExcel(id=1, col_name="col1", sheet_name="view2", cell_value="CHANGE"),
    #         ChangeFromDefaultExcel(id=1, col_name="col1", sheet_name="view3", cell_value=""),
    #     }
    # ),

    # #inconsistent changes - 409 conflict http ! + change everywhere + change to blank - delete cell 
    # AllChangesFromDefaultExcels( 
    #     { 
    #         ChangeFromDefaultExcel(id=4, col_name="col5", sheet_name="view1", cell_value="CHANGE"),
    #         ChangeFromDefaultExcel(id=4, col_name="col5", sheet_name="view3", cell_value="CHANGE2"),
    #     }
    # ),

] 
)
def test_simple_changes(client, cursor_with_all_views, all_sheets_fixture, changes_from_default, file_version_dir_tests):

    all_sheets_after_implementing_changes = copy.deepcopy(all_sheets_fixture)
    all_sheets_after_implementing_changes.implement_changes_from_default_excel(changes_from_default)

    expected_changes_after_request = ExpectedChangesInExcelsAfterUpdateDB(changes_from_default)
    print("expected changes: ", expected_changes_after_request.__dict__ )   

    with create_excel_files_based_on_all_sheets(all_sheets_after_implementing_changes , file_version_dir_tests):



        with mute_stdout():
            response = client.put("/update_db")

        if expected_changes_after_request.error:
            print("actual response code: ", response.status_code)
            assert expected_changes_after_request.error == response.status_code
            return

        expected_all_sheets_after_request = copy.deepcopy(all_sheets_fixture)

        expected_all_sheets_after_request.implement_changes( expected_changes_after_request )

        # time.sleep(10)
        # print("random place 3")
        # os.system(r'C:\Users\codya\programming\handle.exe C:\Users\codya\programming\actual_env\file_version_dir_tests\file3.xlsx')

        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert_db_consistent(cursor_with_all_views) # is the views table consistent with the actual views

        assert_match_sheet_fixtures_files( expected_all_sheets_after_request , file_version_dir_tests) # do the sheet fixtures match the excels?

        # time.sleep(10)
        # print("random place 4")
        # os.system(r'C:\Users\codya\programming\handle.exe C:\Users\codya\programming\actual_env\file_version_dir_tests\file3.xlsx')
        
        assert_match_sheet_fixtures_db(cursor_with_all_views, expected_all_sheets_after_request.get_all_sheets() ) 

        # print("random place 5")
        # os.system(r'C:\Users\codya\programming\handle.exe C:\Users\codya\programming\actual_env\file_version_dir_tests\file3.xlsx')








#this function:
# assert resposne is succcessful - 204
# makes sure db is consistent - the views in the views table exist as views
# makes sure directory contains the exact files that are in db
# makes sure files match fixtures
#       file names in dir are as expected from fixtures
#       file contents match fixtures
# makes sure db matches fixtures. both conntent and view count

# def test_perfect_files(client, cursor_with_all_views, all_sheets_fixture, file_version_dir_tests):

#     with create_excel_files_based_on_all_sheets(all_sheets_fixture , file_version_dir_tests):
    
#         response = client.put("/update_db")

#         if response.status_code != status.HTTP_204_NO_CONTENT:
#             print("\n\n\nresponse.json() = \n", response.json())

#         assert response.status_code == status.HTTP_204_NO_CONTENT
#         assert_db_consistent(cursor_with_all_views) # is the views table consistnet with the actual views

#         assert_match_sheet_fixtures_files( all_sheets_fixture , file_version_dir_tests) # do the sheet fixtures match the excels?


#         assert_match_sheet_fixtures_db(cursor_with_all_views, all_sheets_fixture.get_all_sheets() ) 
#         #make sure the sheet fixures match the views of database 





# @pytest.mark.parametrize( "changes_from_default_excels, changes"





























# def test_new_f(all_sheets_fixture):
#     print(all_sheets_fixture.files_dict, "\n\n\n", all_sheets_fixture.get_all_sheets(), "\n\n\n",  all_sheets_fixture.get_all_file_names() )
    
# def test_update_db(client):
#     assert client.put("/update_db").status_code == status.HTTP_204_NO_CONTENT

# def test_created_view(cursor_with_all_views):
#     cursor_with_all_views.execute("select * from views")
#     print(cursor_with_all_views.fetchall())
#     cursor_with_all_views.execute("select * from view1")
#     print(cursor_with_all_views.fetchall())
#     cursor_with_all_views.execute("select * from view2")
#     print(cursor_with_all_views.fetchall())
#     cursor_with_all_views.execute("select * from view3")
#     print(cursor_with_all_views.fetchall())
#     cursor_with_all_views.execute("select * from view4")
#     print(cursor_with_all_views.fetchall())

# def test_view1_df( view1_df ):
#     print("view1_df:\n", view1_df)

# def test_read_juan_file( created_excel_file_path_file1 ):
#     subprocess.run(["python", "myprint.py", created_excel_file_path_file1], check=True)

# def test_read_files_v2(created_sheet_fixture_dict):
#     subprocess.run(["python", "myprint.py", "file_version_dir_tests/file1.xlsx"], check=True)
#     subprocess.run(["python", "myprint.py", "file_version_dir_tests/file2.xlsx"], check=True)
#     subprocess.run(["python", "myprint.py", "file_version_dir_tests/file3.xlsx"], check=True)

# def test_created_mytb_excel_file(cursor, created_mytb_excel_file):
#     subprocess.run(["python", "myprint.py", "file_version_dir_tests/mytb.xlsx"], check=True)

# def test_created_table(cursor_with_created_mytb):
#     cursor_with_created_mytb.execute("""
#         SELECT
#             column_name,
#             data_type,
#             character_maximum_length,
#             is_nullable,
#             column_default
#         FROM
#             information_schema.columns
#         WHERE
#             table_name = 'mytb';
#     """)
#     print(cursor_with_created_mytb.fetchall())

#     cursor_with_created_mytb.execute("SELECT * FROM mytb;")
#     print(cursor_with_created_mytb.fetchall())




# @pytest.mark.parametrize("payload", [ 
#     ([{
#         "ids" : [7, 70, 5, 1, 3, 100],
#         "view_name" : "view1"
#     }])
    
#     ])
# def test_change_ids(client, payload):
#     response = client.put("/change_ids" , json=payload )
#     assert response.status_code == status.HTTP_200_OK
    

# @pytest.mark.parametrize("payload", [ 
#     ([{
#         "ids" : [90],
#         "view_name" : "view1"
#     }])
    
#     ])
# def test_add_idss(client, payload):
#     response = client.post("/add_ids", json=payload)
#     # print(response.json())
#     assert response.status_code == status.HTTP_200_OK


# @pytest.mark.parametrize("payload", [ 
#     ([{
#         "ids" : [7, 70, 5, 1, 3, 100, 7, 70, 5, 1, 3, 100],
#         "view_name" : "view1"
#     }])
    
#     ])
# def test_change_ids_allow_dups_in_input(client, payload):
#     response = client.put("/change_ids_allow_dups_in_input", json=payload)
#     assert response.status_code == status.HTTP_200_OK


# @pytest.mark.parametrize("payload", [ 
#     ([{
#         "ids" : [90, 90,90,90, 70],
#         "view_name" : "view1"
#     }])
    
#     ])
# def test_add_ids_allow_dups_in_input(client, payload):
#     response = client.put("/add_ids_allow_dups_in_input", json=payload)
#     assert response.status_code == status.HTTP_200_OK


# @pytest.mark.parametrize("payload", [ 
#     ([{
#         "ids" : [90, 100],
#         "view_name" : "view1"
#     }])
    
#     ])
# def test_remove_ids(client, payload):
#     response = client.put("/remove_ids", json=payload)
#     assert response.status_code == status.HTTP_200_OK