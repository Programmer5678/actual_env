import pytest
from api.main import app
from fastapi.testclient import TestClient
from api.dependencies import Dependencies, get_dependencies, open_db, finish_db
from .common_fixtures import *
from .db_fixtures import *
from .file_related_fixtures.excel_fixtures import *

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
def client(cursor, file_version_dir_tests):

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
