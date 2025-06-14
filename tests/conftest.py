import pytest
from api.main import app
from fastapi.testclient import TestClient
from api.dependencies import Dependencies, get_dependencies, open_db, finish_db
import os
import pandas as pd
from contextlib import contextmanager

from handle_views import create_view
from view_info import ViewInfo

import psycopg
from psycopg import sql

from pandas import DataFrame 

import copy
import subprocess

from typing import List

# Fixture to provide a database cursor for use in tests
@pytest.fixture
def cursor():
    conn = cur = None

    try:
        # Open a connection to the "cdb_test" test database and get the cursor
        (conn, cur) = open_db("cdb_test")
        yield cur  # Yield the cursor to the test, without committing changes
    finally:
        # Always close the connection and cursor after the test completes
        finish_db(conn, cur)

# Fixture to provide a FastAPI test client with overridden dependencies
@pytest.fixture
def client(cursor,file_version_dir_tests ):

    def override_get_dependencies():
        # Override app dependencies with test values:
        # - file version dir for tests
        # - test database cursor
        # - disable git commit behavior
        yield Dependencies(file_version_dir=file_version_dir_tests, cur=cursor, git_commit=False)

    # Apply the override
    app.dependency_overrides[get_dependencies] = override_get_dependencies
    try:
        yield TestClient(app)  # Provide the test client with the overridden deps
    finally:
        # Clean up by clearing the dependency overrides after the test
        app.dependency_overrides.clear()

# Context manager to safely create a temporary file for testing




# Directory used specifically for storing test-related file versions
@pytest.fixture
def file_version_dir_tests():
    return "file_version_dir_tests"


#mytb_df for tests
@pytest.fixture
def mytb_df():

    cols = [ ('col' + str(i) ) for i in range(1,9) ] #the (non-id) cols are col1,col2,...col8
    ids = [ ('id' + str(i) ) for i in range(1,9) ] # ids 1 to 8

    mytb_df_data = [
         [id_num] + [ cols[col_num-1] + ids[id_num-1] #id_num = X , col_num = Y --> contents idXcolY
         for col_num in range(1,9) ] 
         for id_num in range(1,9) ]  #

    mytb_df_data[3][5] = '' # column 4 id 3 is NOT 'id3col4' rather '' for testing purposes.


    mytb_df_columns = ['id'] + cols  
    mytb_df = pd.DataFrame(mytb_df_data, columns = mytb_df_columns) # create dataframe from this list of lists

    return mytb_df


@pytest.fixture 
def file1_name():
    return "file1"

@pytest.fixture 
def file2_name():
    return "file2"

@pytest.fixture 
def file3_name():
    return "file3"


@pytest.fixture
def view1(file1_name):
    # view1 = ids = 6, 1, 4 in this order cols = 5, 1, 2 → file_name = file1
    return ViewInfo.create(
        name="view1",
        file_name=file1_name,
        ids=[6, 1, 4],
        col_names=["id", "col5", "col1", "col2"]
    )

@pytest.fixture
def view2(file1_name):
    # view2 = ids = 1, 6, 7 in this order cols = 1, 2, 3 → file_name = file1
    return ViewInfo.create(
        name="view2",
        file_name=file1_name,
        ids=[1, 6, 7],
        col_names=["id", "col1", "col2", "col3"]
    )

@pytest.fixture
def view3(file2_name):
    # View3 =  ids 1, 4, 8  cols = 1, 2, 5, 8 → file_name = file2
    return ViewInfo.create(
        name="view3",
        file_name=file2_name,
        ids=[1, 4, 8],
        col_names=["id", "col1", "col2", "col5", "col8"]
    )

@pytest.fixture
def view4(file3_name):
    # View4 = ids = None cols = 1 → file_name = file3
    return ViewInfo.create(
        name="view4",
        file_name=file3_name,
        ids=[],
        col_names=["id", "col1"]
    )





















def create_mytb_table(cursor, col_names):
    """
    Creates the table 'mytb' with columns id (PK) and col1 to col8 as VARCHAR(100).
    """

    # Create SQL fragment: "col_name" VARCHAR(100) for each non-primary-key column
    varchar_columns_sql = sql.SQL(", ").join(
        sql.Identifier(col_name) + sql.SQL(" VARCHAR(100)")
        for col_name in col_names[1:]  # Skip the primary key
    )

    # Build full CREATE TABLE query with dynamic columns
    create_table_sql = sql.SQL("""
        CREATE TABLE mytb (
            {primary_key} INT PRIMARY KEY,
            {other_columns}
        )
    """).format(
        primary_key=sql.Identifier(col_names[0]),
        other_columns=varchar_columns_sql
    )

    cursor.execute(create_table_sql)

def insert_sample_data_into_mytb(cursor, mytb_df):
    """
    Inserts 8 rows into 'mytb'.
    Each column col1 to col8 gets a string like 'colX id N' where N is the row id.
    """
    for row_id in range(8):

        # values = sql.SQL(",").join( mytb_df.iloc[row_id] )

        cursor.execute(
            sql.SQL(
            """
            INSERT INTO mytb
            VALUES ( %s, %s, %s, %s, %s, %s, %s, %s, %s )
            """),

            list(mytb_df.iloc[ row_id ])
        )

@pytest.fixture
def cursor_with_created_mytb(cursor, mytb_df):
    """
    Pytest fixture that:
    - Creates the 'mytb' table,
    - Inserts sample data,
    - Clears col5 for row with id=4,
    then yields the cursor for tests.
    """
    create_mytb_table(cursor, list(mytb_df.columns) )
    insert_sample_data_into_mytb(cursor, mytb_df)
    yield cursor



@pytest.fixture
def cursor_with_created_view1(cursor_with_created_mytb, view1):
    create_view(cursor_with_created_mytb, view1)
    yield cursor_with_created_mytb

@pytest.fixture
def cursor_with_created_view2(cursor_with_created_mytb, view2):
    create_view(cursor_with_created_mytb, view2)
    yield cursor_with_created_mytb

@pytest.fixture
def cursor_with_created_view3(cursor_with_created_mytb, view3):
    create_view(cursor_with_created_mytb, view3)
    yield cursor_with_created_mytb

@pytest.fixture
def cursor_with_created_view4(cursor_with_created_mytb, view4):
    create_view(cursor_with_created_mytb, view4)
    yield cursor_with_created_mytb



@pytest.fixture
def cursor_with_all_views(cursor, cursor_with_created_view1, cursor_with_created_view2, cursor_with_created_view3 , cursor_with_created_view4):
    yield cursor































#takes in a ViewInfo(so name of view, ids, col_names) and a table df 
#--> extract df of view(not from table sql from the table_df fixture!)
def extract_view_df_from_table_df(view : ViewInfo, table_df : DataFrame):
    return table_df[table_df['id'].isin(view.ids)][ view.col_names]



class Sheet:

    # def get_sheet_belongs_to_file():
    #     res = self.view_info.file_name
    #     if not res:
    #         raise Exception("sheet {self.view_info.name} doesnt belong to file! use set_sheet_belongs_to_file!")
    #     return res

    #set the file which sheet belongs to 
    def set_sheet_belongs_to_file(self, file_name):
        self.view_info.file_name = file_name

    def __init__(self, view_info, table_df):
        self.view_info = view_info
        self.sheet_df = extract_view_df_from_table_df(view = view_info, table_df = table_df)


#the foollowing fixtures contian not just the view infos according to viewX fixtures but also the dfs
# according to the mytb fixture, making changes in mytb visible immediately here
#these views with df are meant to be 'perfect' as they rely on the mytb_df so the fixtures match 1 to 1 with the table...
#if we want evils - we need evil_sheet_view1_no_file_attached not to rely on mytb_df for example. OR to rely on view with df AND then 'sin'
# and change the view with df thus the fixtures no longer correspond to table and we can make changes and even evil changes hehe :)
@pytest.fixture
def sheet_view1_no_file_attached(view1, mytb_df):
    return Sheet(view1, mytb_df)

@pytest.fixture
def sheet_view2_no_file_attached(view2, mytb_df):
    return Sheet(view2, mytb_df)

@pytest.fixture
def sheet_view3_no_file_attached(view3, mytb_df):
    return Sheet(view3, mytb_df)

@pytest.fixture
def sheet_view4_no_file_attached(view4, mytb_df):
    return Sheet(view4, mytb_df)


#function used to "attach" fixtures like view*_with_df to a file 
# this makes the fixtures super modular so we can attach and view to any any df --> view_with_df then attach to any file 
# view with df attached to file!
def attach_file_to_sheet(obj : Sheet, file_name):
    res = copy.deepcopy(obj)
    res.set_sheet_belongs_to_file(file_name)
    return res


#fixture for view1 with file1 attached to be used by fixture creating file1
@pytest.fixture
def sheet_view1_file1(sheet_view1_no_file_attached, file1_name):
    return attach_file_to_sheet(sheet_view1_no_file_attached, file1_name)

@pytest.fixture
def sheet_view2_file1(sheet_view2_no_file_attached, file1_name):
    return attach_file_to_sheet(sheet_view2_no_file_attached, file1_name)

@pytest.fixture
def sheet_view3_file2(sheet_view3_no_file_attached, file2_name):
    return attach_file_to_sheet(sheet_view3_no_file_attached, file2_name)

@pytest.fixture
def sheet_view4_file3(sheet_view4_no_file_attached, file3_name):
    return attach_file_to_sheet(sheet_view4_no_file_attached, file3_name)


























#create mytb excel file from the mytb dataframe + the directory to create in 
#autouse because all tests need this mytb_excel created for sure.
@pytest.fixture(autouse=True)
def created_mytb_excel_file(mytb_df, file_version_dir_tests):

    FNAME = "mytb"

    with create_file(file_version_dir_tests=file_version_dir_tests, file_name=FNAME+".xlsx") as file_path:
        mytb_df.to_excel(file_path, index=False )



@contextmanager
def create_excel_based_on_sheets( sheets : List[Sheet], 
 file_name, file_version_dir_tests):

    # Create a temporary file with the name file_name + '.xlsx'
    with create_file(file_version_dir_tests=file_version_dir_tests, file_name=file_name+".xlsx") as file_path:
        with pd.ExcelWriter(file_path, engine='openpyxl', mode='w') as writer:
            for s in sheets:
                s.sheet_df.to_excel(writer, sheet_name=s.view_info.name , index=False)

        yield { file_name : sheets }


@pytest.fixture
def created_excel_file_path_file1(sheet_view1_file1, sheet_view2_file1
, file_version_dir_tests, file1_name):

    with create_excel_based_on_sheets( [sheet_view1_file1, sheet_view2_file1],
    file1_name, file_version_dir_tests) as f:
        # subprocess.run(["python", "myprint.py", "file_version_dir_tests/file1.xlsx"], check=True)
        yield f

@pytest.fixture
def created_excel_file_path_file2(sheet_view3_file2
, file_version_dir_tests, file2_name):

    with create_excel_based_on_sheets( [sheet_view3_file2],
    file2_name, file_version_dir_tests) as f:
        yield f

@pytest.fixture
def created_excel_file_path_file3(sheet_view4_file3, file_version_dir_tests, file3_name):
    with create_excel_based_on_sheets( [sheet_view4_file3], 
    file3_name, file_version_dir_tests) as f:
        yield f


@pytest.fixture 
def perfect_excel_files(created_excel_file_path_file1, created_excel_file_path_file2, created_excel_file_path_file3):
    yield created_excel_file_path_file1 | created_excel_file_path_file2 | created_excel_file_path_file3




        

