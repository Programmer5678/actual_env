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


# Directory used specifically for storing test-related file versions
@pytest.fixture
def file_version_dir_tests():
    return "file_version_dir_tests"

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
@contextmanager
def create_file(file_name, file_version_dir_tests):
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
        # if os.path.exists(file_path):
        #     os.remove(file_path)



@pytest.fixture
def sample_mytb_df():

    cols = [ ('col' + str(i) ) for i in range(1,9) ]
    ids = [ ('id' + str(i) ) for i in range(1,9) ]

    sample_mytb_df_data = [
         [id_num] + [ cols[col_num-1] + ids[id_num-1] 
         for col_num in range(1,9) ] 
         for id_num in range(1,9) ]
    sample_mytb_df_data[3][5] = '' #id3 , col5
    sample_mytb_df_columns = ['id'] + cols  
    sample_mytb_df = pd.DataFrame(sample_mytb_df_data, columns = sample_mytb_df_columns)

    return sample_mytb_df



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


def insert_sample_data_into_mytb(cursor, sample_mytb_df):
    """
    Inserts 8 rows into 'mytb'.
    Each column col1 to col8 gets a string like 'colX id N' where N is the row id.
    """
    for row_id in range(8):

        # values = sql.SQL(",").join( sample_mytb_df.iloc[row_id] )

        cursor.execute(
            sql.SQL(
            """
            INSERT INTO mytb
            VALUES ( %s, %s, %s, %s, %s, %s, %s, %s, %s )
            """),

            list(sample_mytb_df.iloc[ row_id ])
        )

@pytest.fixture
def cursor_with_created_mytb(cursor, sample_mytb_df):
    """
    Pytest fixture that:
    - Creates the 'mytb' table,
    - Inserts sample data,
    - Clears col5 for row with id=4,
    then yields the cursor for tests.
    """
    create_mytb_table(cursor, list(sample_mytb_df.columns) )
    insert_sample_data_into_mytb(cursor, sample_mytb_df)
    yield cursor

@pytest.fixture
def view1():
    # view1 = ids = 6, 1, 4 in this order cols = 5, 1, 2 → file_name = file1
    return ViewInfo.create(
        name="view1",
        file_name="file1",
        ids=[6, 1, 4],
        col_names=["id", "col5", "col1", "col2"]
    )

@pytest.fixture
def view2():
    # view2 = ids = 1, 6, 7 in this order cols = 1, 2, 3 → file_name = file1
    return ViewInfo.create(
        name="view2",
        file_name="file1",
        ids=[1, 6, 7],
        col_names=["id", "col1", "col2", "col3"]
    )

@pytest.fixture
def view3():
    # View3 =  ids 1, 4, 8  cols = 1, 2, 5, 8 → file_name = file2
    return ViewInfo.create(
        name="view3",
        file_name="file2",
        ids=[1, 4, 8],
        col_names=["id", "col1", "col2", "col5", "col8"]
    )

@pytest.fixture
def view4():
    # View4 = ids = None cols = 1 → file_name = file3
    return ViewInfo.create(
        name="view4",
        file_name="file3",
        ids=[],
        col_names=["id", "col1"]
    )


def extract_view_df_from_table_df(view : ViewInfo, table_df : DataFrame):
    return table_df[table_df['id'].isin(view.ids)][ view.col_names]


class ViewInfoAndDFromTable:
    def __init__(self, view_info, table_df):
        self.view_info = view_info
        self.view_df_from_table = extract_view_df_from_table_df(view = view_info, table_df = table_df)

# @pytest.fixture
# def view1_with_df(view1, sample_mytb_df):
#     return {"df" : extract_view_df_from_table_df(view = view1, table_df = sample_mytb_df), "view_info" : view1 }

# @pytest.fixture
# def view2_with_df(view2, sample_mytb_df):
#     return {"df" : extract_view_df_from_table_df(view = view2, table_df = sample_mytb_df), "view_info" : view1 }

# @pytest.fixture
# def view3_with_df(view3, sample_mytb_df):
#     return {"df" : extract_view_df_from_table_df(view = view1, table_df = sample_mytb_df), "view_info" : view1 }

# @pytest.fixture
# def view4_with_df(view4, sample_mytb_df):
#     return {"df" : extract_view_df_from_table_df(view = view1, table_df = sample_mytb_df), "view_info" : view1 }

@pytest.fixture
def view1_with_df(view1, sample_mytb_df):
    return ViewInfoAndDFromTable(view1, sample_mytb_df)

@pytest.fixture
def view2_with_df(view2, sample_mytb_df):
    return ViewInfoAndDFromTable(view2, sample_mytb_df)

@pytest.fixture
def view3_with_df(view3, sample_mytb_df):
    return ViewInfoAndDFromTable(view3, sample_mytb_df)

@pytest.fixture
def view4_with_df(view4, sample_mytb_df):
    return ViewInfoAndDFromTable(view4, sample_mytb_df)


@pytest.fixture 
def file1_name():
    return "file1"

@pytest.fixture 
def file2_name():
    return "file2"

@pytest.fixture 
def file3_name():
    return "file3"

#function used to "attach" fixtures like view*_with_df to a file 
def attach_file_to(obj : ViewInfoAndDFromTable, file_name):
    res = copy.deepcopy(obj)
    res.view_info.file_name = file_name
    return res



#fixture for view1 with file1 attached to be used by fixture creating file1
@pytest.fixture
def view1_with_df_attached_to_file1(view1_with_df, file1_name):
    return attach_file_to(view1_with_df, file1_name)

@pytest.fixture
def view2_with_df_attached_to_file1(view2_with_df, file1_name):
    return attach_file_to(view2_with_df, file1_name)

@pytest.fixture
def view3_with_df_attached_to_file2(view3_with_df, file2_name):
    return attach_file_to(view3_with_df, file2_name)

@pytest.fixture
def view4_with_df_attached_to_file3(view4_with_df, file3_name):
    return attach_file_to(view4_with_df, file3_name)





@pytest.fixture(autouse=True)
def created_mytb_excel_file(sample_mytb_df, file_version_dir_tests):

    FNAME = "mytb"

    with create_file(file_version_dir_tests=file_version_dir_tests, file_name=FNAME+".xlsx") as file_path:
        sample_mytb_df.to_excel(file_path, index=False )


@pytest.fixture
def created_excel_file_path_file1(view1_with_df_attached_to_file1, view2_with_df_attached_to_file1
, file_version_dir_tests, file1_name):
    """
    Creates an Excel file with two sheets ('view1' and 'view2') from the given DataFrames.
    Yields the path to the created file.
    """

    # Create a temporary file with the name 'file1.xlsx'
    with create_file(file_version_dir_tests=file_version_dir_tests, file_name=file1_name+".xlsx") as file_path:

        # Open an Excel writer using the specified file path
        with pd.ExcelWriter(file_path, engine='openpyxl', mode='w') as writer:
            # Write view1_df to the 'view1' sheet
            view1_with_df_attached_to_file1.view_df_from_table.to_excel(writer, sheet_name=view1_with_df_attached_to_file1.view_info.name , index=False)
            # Write view2_df to the 'view2' sheet
            view2_with_df_attached_to_file1.view_df_from_table.to_excel(writer, sheet_name=view2_with_df_attached_to_file1.view_info.name, index=False)

        yield { file1_name : [ view1_with_df_attached_to_file1, view2_with_df_attached_to_file1 ] }


@pytest.fixture 
def created_excel_file_path_file2(view3_with_df_attached_to_file2, file_version_dir_tests, file2_name):


    with create_file(file_version_dir_tests=file_version_dir_tests, file_name=file2_name + ".xlsx") as file_path:
        view3_with_df_attached_to_file2.view_df_from_table.to_excel(file_path, sheet_name=view3_with_df_attached_to_file2.view_info.name, index=False )
        
        yield { file2_name : [view3_with_df_attached_to_file2] }

@pytest.fixture 
def created_excel_file_path_file3(view4_with_df_attached_to_file3, file_version_dir_tests, file3_name):


    with create_file(file_version_dir_tests=file_version_dir_tests, file_name=file3_name + ".xlsx") as file_path:
        view4_with_df_attached_to_file3.view_df_from_table.to_excel(file_path, sheet_name=view4_with_df_attached_to_file3.view_info.name, index=False )
        
        yield { file3_name : [ view4_with_df_attached_to_file3 ] }



@pytest.fixture 
def perfect_excel_files(created_excel_file_path_file1, created_excel_file_path_file2, created_excel_file_path_file3):
    yield created_excel_file_path_file1 | created_excel_file_path_file2 | created_excel_file_path_file3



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



# @pytest.fixture
# def cursor_with_created_view1(cursor):

        

