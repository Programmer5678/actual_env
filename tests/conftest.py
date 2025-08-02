import os
import random
import string
import pytest
from main import app
from fastapi.testclient import TestClient
from api.dependencies import Dependencies, get_dependencies, open_db, finish_db
from .fixtures.misc_fixtures import *
from .fixtures.db_fixtures import *
from .fixtures.file_related_fixtures.sheet_fixtures import all_sheets_fixture
from dataclasses import dataclass


@pytest.fixture(scope="session")
def db_cursor():
    conn = cur = None

    try:
        # Open a connection to the "cdb_test" test database and get the cursor
        (conn, cur) = open_db("cdb_test")
        yield cur  # Yield the cursor to the test, without committing changes
    finally:
        # Always close the connection and cursor after the test completes
        finish_db(conn, cur)




def create_client_from_cursor(cursor, file_version_dir, sync_share_local):
    @contextmanager
    def res():
        def override_get_dependencies():
            # Override app dependencies with test values:
            # - file version dir for tests
            # - test database cursor
            # - disable git commit behavior
            # sync_share_local - should i sync share (foward at start, back at end) with local? or work just with local

            return Dependencies(file_version_dir=file_version_dir, cur=cursor, git_commit=False, sync_share_local=sync_share_local)

        # Apply the override
        app.dependency_overrides[get_dependencies] = override_get_dependencies
        try:
            yield TestClient(app)  # Provide the test client with the overridden deps
        finally:
            # Clean up by clearing the dependency overrides after the test
            app.dependency_overrides.clear()
        
    return res

# Fixture to provide a FastAPI test client with overridden dependencies
@pytest.fixture
def client_sync(cursor_with_all_views, file_version_dir_tests):

    ctx = create_client_from_cursor(cursor_with_all_views, file_version_dir_tests, sync_share_local=True)

    # open it and yield the created client 
    with ctx() as client:
        yield client

# Fixture to provide a FastAPI test client with overridden dependencies
# this client has no sync dependency - so we dont test sync from share folder to local rather test directly on local
@pytest.fixture
def client_no_sync(cursor_with_all_views, file_version_dir_tests):

    ctx = create_client_from_cursor(cursor_with_all_views, file_version_dir_tests, sync_share_local=False)

    # open it and yield the created client 
    with ctx() as client:
        yield client


@dataclass
class ContextForTests:
    client: any
    cursor_with_all_views: any
    all_sheets_fixture: any # ExcelSheetBundle
    file_version_dir_tests: any
    mytb_df: any  # pd.DataFrame



#this is a context without sync. we pass the file_version_dir_tests directly
# as dir to create files for tests in, and the client_no_sync
@pytest.fixture
def context_for_tests_local(client_no_sync, cursor_with_all_views, all_sheets_fixture, file_version_dir_tests, mytb_df):
    

    return ContextForTests(
        client=client_no_sync,
        cursor_with_all_views=cursor_with_all_views,
        all_sheets_fixture=all_sheets_fixture,
        file_version_dir_tests=file_version_dir_tests,
        mytb_df=mytb_df
    )

@pytest.fixture
def cursor_with_all_views_and_file_sync_table(cursor_with_all_views, share_folder):
    cursor_with_all_views.execute( "select file_name from views" )
    file_names = set( el[0] for el in cursor_with_all_views.fetchall() )

    cursor_with_all_views.execute("create table file_sync ( file_name varchar(100) primary key, link varchar(100) )")
    for fn in file_names:
        cursor_with_all_views.execute("insert into file_sync values(%s , %s ) ", (fn, os.path.join(share_folder, fn+".xlsx")) )

    cursor_with_all_views.execute("insert into file_sync values(%s , %s )", ("mytb", os.path.join(share_folder, "mytb"+".xlsx")) )

    cursor_with_all_views.execute("select * from file_sync")
    # print( "This is the result: ", cursor_with_all_views.fetchall() )

    return cursor_with_all_views

#this is a context WITH sync. we pass the share_folder - the directory of the share 
# as dir to create files for tests in, and the client_sync 
#cursor with file sync table in addition to views.
@pytest.fixture
def context_for_tests_share_with_sync(client_sync, cursor_with_all_views_and_file_sync_table, all_sheets_fixture, share_folder, mytb_df):
    

    return ContextForTests(
        client=client_sync,
        cursor_with_all_views=cursor_with_all_views_and_file_sync_table,
        all_sheets_fixture=all_sheets_fixture,
        file_version_dir_tests=share_folder,
        mytb_df=mytb_df
    )







