import random
import string
import pytest
from api.main import app
from fastapi.testclient import TestClient
from api.dependencies import Dependencies, get_dependencies, open_db, finish_db
from .fixtures.misc_fixtures import *
from .fixtures.db_fixtures import *
from .fixtures.file_related_fixtures.excel_fixtures import *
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


# creates a funcction scope cursor 
# - meaning everything happening inside client scope is rolled back at end of function
# but the session scope cursor is preserved. all this is done using savepoints
def create_function_scope_cursor_from_session_scope_cursor(cur):
    @contextmanager
    def res():
        savepoint_name = "sp_" + ''.join(random.choices(string.ascii_letters, k=8))
        try:
            cur.execute(f"SAVEPOINT {savepoint_name}")
            yield cur
        finally:
            cur.execute(f"ROLLBACK TO SAVEPOINT {savepoint_name}")
    return res

@pytest.fixture
def cursor_with_all_views(cursor_with_all_views_session_scope):
    # get the context manager from the factory function
    ctx = create_function_scope_cursor_from_session_scope_cursor(cursor_with_all_views_session_scope)
    
    # open it and yield the cursor
    with ctx() as cur:
        yield cur


def create_client_from_cursor(cursor, file_version_dir_tests):
    @contextmanager
    def res():
        def override_get_dependencies():
            # Override app dependencies with test values:
            # - file version dir for tests
            # - test database cursor
            # - disable git commit behavior
            return Dependencies(file_version_dir=file_version_dir_tests, cur=cursor, git_commit=False)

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
def client(cursor_with_all_views, file_version_dir_tests):

    ctx = create_client_from_cursor(cursor_with_all_views, file_version_dir_tests)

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

# @pytest.fixture(blah)


@pytest.fixture
def context_for_tests(client, cursor_with_all_views, all_sheets_fixture, file_version_dir_tests, mytb_df):
    

    return ContextForTests(
        client=client,
        cursor_with_all_views=cursor_with_all_views,
        all_sheets_fixture=all_sheets_fixture,
        file_version_dir_tests=file_version_dir_tests,
        mytb_df=mytb_df
    )
