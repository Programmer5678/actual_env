from fastapi import status                      # Used in response.status_code == status.HTTP_204_NO_CONTENT
import pytest                                   # Used for the `@pytest.mark.parametrize` decorators (even if commented)
from legal_excel import does_dir_contain_files_as_expected  # Used in assert_directory_files_match
from fn_to_excel_fn import file_name_to_excel_file_name     # Used indirectly via assertions down the call chain
from get_view_names_of_file_from_views_table import get_view_names_of_file_from_views_table  # Referenced (though commented out)


from tests.test_function_helpers.db_consistent import assert_db_consistent
from tests.test_function_helpers.excels_match_sheet_fixtures import assert_match_sheet_fixtures_files
from tests.test_function_helpers.db_matches_sheet_fixtures import assert_match_sheet_fixtures_db


def flatten_fixtures(fixtures_dict):
    """Flatten dict values (list of fixtures) into a single list."""
    return [item for sublist in fixtures_dict.values() for item in sublist]

















from contextlib import ExitStack, contextmanager
from tests.file_related_fixtures.sheet_fixtures import ExcelSheetBundle, Sheet
from typing import List
from .common_fixtures import create_file
import pandas as pd
import subprocess

#this function:
# assert resposne is succcessful - 204
# makes sure db is consistent - the views in the views table exist as views
# makes sure directory contains the exact files that are in db
# makes sure files match fixtures
#       file names in dir are as expected from fixtures
#       file contents match fixtures
# makes sure db matches fixtures. both conntent and view count
# def test_perfect_files(client, cursor_with_all_views, sheet_fixture_dict , file_version_dir_tests):
#     response = client.put("/update_db")

#     if response.status_code != status.HTTP_204_NO_CONTENT:
#         print("\n\n\nresponse.json() = \n", response.json())
#     assert response.status_code == status.HTTP_204_NO_CONTENT

#     assert_db_consistent(cursor_with_all_views) # is the views table consistnet with the actual views

#     assert_match_sheet_fixtures_files( sheet_fixture_dict , file_version_dir_tests) # do the sheet fixtures match the excels?

#     all_sheet_fixtures = flatten_fixtures(sheet_fixture_dict) # all the sheet fixtures --> all the els of items in dict
#     assert_match_sheet_fixtures_db(cursor_with_all_views, all_sheet_fixtures) #all


def test_perfect_files2(client, cursor_with_all_views, all_sheets_fixture, file_version_dir_tests):

    with create_excel_files_based_on_all_sheets(all_sheets_fixture , file_version_dir_tests):
    
        response = client.put("/update_db")

        if response.status_code != status.HTTP_204_NO_CONTENT:
            print("\n\n\nresponse.json() = \n", response.json())

        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert_db_consistent(cursor_with_all_views) # is the views table consistnet with the actual views

    #     assert_match_sheet_fixtures_files( sheet_fixture_dict , file_version_dir_tests) # do the sheet fixtures match the excels?


        assert_match_sheet_fixtures_db(cursor_with_all_views, all_sheets_fixture.get_all_sheets() )

@contextmanager
def create_excel_based_on_sheets2(sheets: List[Sheet], file_name, file_version_dir_tests):

    # Create a temporary file with the name file_name + '.xlsx'
    with create_file(file_version_dir_tests=file_version_dir_tests, file_name=file_name+".xlsx") as file_path:

        with pd.ExcelWriter(file_path, engine='openpyxl', mode='w') as writer:
            for s in sheets:
                s.sheet_df.to_excel(writer, sheet_name=s.view_info.name, index=False)

        # yield
        yield {file_name: sheets}


@contextmanager
def create_excel_files_based_on_all_sheets(all_sheets : ExcelSheetBundle, file_version_dir_tests):

    file_names = all_sheets.get_all_file_names()

    with ExitStack() as stack:

        for file_name in file_names:
            sheets = all_sheets.get_sheets_of_file(file_name)
            stack.enter_context(  create_excel_based_on_sheets2(sheets, file_name, file_version_dir_tests)  ) 

        yield 




# def test_another(all_sheets_fixture, file_version_dir_tests):
#     with create_excel_files_based_on_all_sheets(all_sheets_fixture, file_version_dir_tests) as boobs:
#         subprocess.run(["python", "myprint.py", "file_version_dir_tests/file1.xlsx"])
#         subprocess.run(["python", "myprint.py", "file_version_dir_tests/file2.xlsx"])
#         subprocess.run(["python", "myprint.py", "file_version_dir_tests/file3.xlsx"])
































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