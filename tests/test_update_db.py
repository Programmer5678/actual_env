from fastapi import status
import pytest
import subprocess

from legal_excel import does_dir_contain_files_as_expected

from get_view_names_of_file_from_views_table import get_view_names_of_file_from_views_table
from fn_to_excel_fn import file_name_to_excel_file_name

import pandas as pd

from psycopg import sql

from utils import get_df_from_cursor


def flatten_fixtures(fixtures_dict):
    """Flatten dict values (list of fixtures) into a single list."""
    return [item for sublist in fixtures_dict.values() for item in sublist]

def assert_directory_files_match(expected_files, directory_path):

    """Helper to assert directory contains expected files."""
    assert does_dir_contain_files_as_expected(expected_files, directory_path)["result"] 
    #this function is also used in the backend



def validate_fixture_dataframes_per_file(fixtures, file_version_dir_tests):

    """
    For each fixture:
    - Set file version directory
    - Extract and validate dataframe from Excel
    - Compare extracted dataframe with expected dataframe from DB
    """
    for fixture in fixtures:
        fixture.view_info.set_file_version_dir(file_version_dir_tests) #this is so i can extract the df
        fixture.view_info.extract_df_from_excel_then_validate() 
        #this line is super important! 
        
        excel_df = fixture.view_info.excel_df 
        df_from_fixtures = fixture.sheet_df.reset_index(drop=True)
        
        assert excel_df.equals(df_from_fixtures), "DataFrames do not match!"

# check:
# sheet_names match view_names
# sheet content matches view
def assert_fixture_and_excel_content_match(fixture_dict, file_version_dir_tests):

    for file_name, views_in_file_fixtures in fixture_dict.items(): 

        print("file_name: ", file_name)

        #check per file because it is suffiecent for n_fixture == n_excel_sheets as weve already
        # checked we have same files,
        #whats left to check is sheets of file match fixtures
        n_fixture = len(views_in_file_fixtures)
        # n_db = len(get_view_names_of_file_from_views_table(cursor, file_name))
        n_excel_sheets = len(pd.ExcelFile(file_name_to_excel_file_name(file_name, file_version_dir_tests)).sheet_names)
        assert n_fixture == n_excel_sheets

        validate_fixture_dataframes_per_file(views_in_file_fixtures, file_version_dir_tests) 


def assert_views_count_matches(fixture_dict, cursor, file_dir):
    """
    For each file:
    - Check that the number of views in:
        1. Fixtures
        2. Database views table
        3. Actual sheets in the Excel file
      are all equal.
    """

    total_count = 0

    for file_name, views in fixture_dict.items(): 
        #whats left to check is sheets of file match fixtures
        n_fixture = len(views)
        # n_db = len(get_view_names_of_file_from_views_table(cursor, file_name))
        n_excel_sheets = len(pd.ExcelFile(file_name_to_excel_file_name(file_name, file_dir)).sheet_names)

        assert n_fixture == n_excel_sheets, (
            f"Mismatch for file '{file_name}': "
            f"{n_fixture=}, {n_db=}, {n_excel_sheets=}"
        )

        total_count += n_fixture
    
    assert len( cursor.execute("select * from views").fetchall() ) == total_count 
    #make sure we dont have extra views attahced to files not part of the fixtures in db






def assert_match_count_fixtures_db(cursor, flattend_fixtures):
    cursor.execute("select * from views")
    n_db = len(cursor.fetchall())
    n_fixture = len(flattend_fixtures)

    assert n_db == n_fixture


def get_col_names_from_table_or_view(cur, name):

    cur.execute("""SELECT column_name
                FROM information_schema.columns
                WHERE table_name = %s
                """, (name ,))

    return set(r.column_name for r in cur.fetchall())
    

def get_number_of_views_in_db(cur):
    cur.execute("""
    SELECT table_name, table_type
    FROM information_schema.tables
    where table_type = 'VIEW' and table_schema='public'
    """)

    return len(cur.fetchall())

# are the number of views (actual views in schema) consistent with number of views in views table?
def is_num_views_consistent_db(cur):
    cur.execute("select name from views")
    n_views_based_on_views_tb = len(cur.fetchall())
    n_views_db = get_number_of_views_in_db(cur)

    return n_views_based_on_views_tb == n_views_db


# for each view in views table check if the view ids and col_names are consistnet
# by actually querying select from view etc.
def are_db_listings_in_views_table_consistent(cur):

    cur.execute("select * from views")
    views_df = get_df_from_cursor(cur)
    for row in views_df.itertuples(index=False):

        if get_col_names_from_table_or_view(cur, row.name) != set(row.col_names):
            return False

        cur.execute( sql.SQL("select id from {view_name}").format(view_name=sql.Identifier(row.name)))
        ids = set(r.id for r in cur.fetchall())

        if ids != set(row.ids):
            return False

    return True

def assert_db_consistent(cur):
    assert is_num_views_consistent_db(cur) #this test is crucial because otherwise it may think view exists
    # even though it doesnt in views table when querying select ... from view_name !!!
    assert are_db_listings_in_views_table_consistent(cur)


#make sure that view name , file_name in the fixture is the same as it is the db - views table
def assert_match_fixture_file_name_and_db_file_name(cursor, view_info_fixture):
    cursor.execute("select file_name from views where name = %s", (view_info_fixture.name, ))
    r = cursor.fetchone()
    assert r and view_info_fixture.file_name == r[0]

# get the views dataframe from the db
def get_view_df_from_db(cursor, view_name):

    cursor.execute( sql.SQL("select * from {view_name} ").format(
        view_name = sql.Identifier(view_name)
    ) )

    return get_df_from_cursor(cursor)

# compare the df in the fixture with df in view with same naem from db
def assert_match_df_fixture_db(cursor, fixture):

    df_from_db = get_view_df_from_db(cursor, fixture.view_info.name )
    df_from_fixture = fixture.sheet_df

    assert df_from_db.equals(df_from_fixture.reset_index(drop=True))

def assert_match_content_fixtures_db(cursor, flattend_fixtures):

    for fixture in flattend_fixtures:

        assert_match_df_fixture_db(cursor, fixture)  
        assert_match_fixture_file_name_and_db_file_name(cursor, fixture.view_info )


def assert_match_fixtures_db(cursor, flattend_fixtures):
    assert_match_content_fixtures_db(cursor, flattend_fixtures)
    assert_match_count_fixtures_db(cursor, flattend_fixtures)


#returns number of views
def assert_match_fixtures_files(perfect_excel_files, file_version_dir_tests):

    file_names_from_fixtures = perfect_excel_files.keys()

    assert_directory_files_match(expected_files = file_names_from_fixtures, directory_path = file_version_dir_tests)
    assert_fixture_and_excel_content_match(perfect_excel_files, file_version_dir_tests)



#this function:
# assert resposne is succcessful - 204
# makes sure db is consistent - the views in the views table exist as views
# makes sure directory contains the exact files that are in db
# makes sure files match fixtures
#       file names in dir are as expected from fixtures
#       file contents match fixtures
# makes sure db matches fixtures. both conntent and view count
def test_perfect_files(client, cursor_with_all_views, perfect_excel_files, file_version_dir_tests):
    response = client.put("/update_db")

    if response.status_code != status.HTTP_204_NO_CONTENT:
        print("\n\n\nresponse.json() = \n", response.json())
    assert response.status_code == status.HTTP_204_NO_CONTENT

    assert_db_consistent(cursor_with_all_views)
    assert_match_fixtures_files( perfect_excel_files , file_version_dir_tests)

    flattend_fixtures = flatten_fixtures(perfect_excel_files)
    assert_match_fixtures_db(cursor_with_all_views, flattend_fixtures)



# def test_file_create_new(created_excel_file_path_file1_new ):

#     print("mmm yummy new")




# def test_file_create_old(created_excel_file_path_file1_old ):
    
#     print("mmm yummy old")









# tests that test perfect files works ive tried


#     import os
#     with open(os.path.join("file_version_dir_tests", "boobs.xlsx"), "w") as f:
#         f.write("print('hello')\n")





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

# def test_read_files_v2(created_perfect_excel_files):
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