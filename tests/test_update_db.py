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