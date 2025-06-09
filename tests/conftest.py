import pytest
from api.main import app
from fastapi.testclient import TestClient
from api.dependencies import Dependencies, get_dependencies, open_db, finish_db
import os
import pandas as pd
from contextlib import contextmanager

FILE_VERSION_DIR_TESTS="file_version_dir_tests"

@pytest.fixture
def cursor():
    conn = cur = None
    
    try:
        (conn, cur) = open_db("cdb")
        yield cur #no commit! no real changes to test db!
    finally:
        finish_db(conn, cur)  

@pytest.fixture
def client(cursor):
    def override_get_dependencies():
        yield Dependencies(file_version_dir=FILE_VERSION_DIR_TESTS, cur=cursor , git_commit=False)

    app.dependency_overrides[get_dependencies] = override_get_dependencies
    try:
        yield TestClient(app)
    finally:
        app.dependency_overrides.clear()

@contextmanager
def create_file(file_name):

    fileObject  = None
    file_path = FILE_VERSION_DIR_TESTS + "/" + file_name

    if(os.path.exists(file_path)):
        raise Exception("pytest - trying to create file that already exists")

    try:
        fileObject = open(file_path, "w")
        # fileObject.write("this is the contents of file! hi!")
        fileObject.close()
        yield file_path

    finally:
        if fileObject and not fileObject.closed:
            fileObject.close()

        # if os.path.exists(file_path):
        #     os.remove(file_path)


@pytest.fixture
def created_excel_file_path():

    with create_file(file_name = "example.xlsx") as file_path:

        data = [
            [1, "id=1, col 1",  "id=1, col 2"],
            [2, "id=2, col 1",  "id=2, col 2"],
            [3, "id=3, col 1",  "id=3, col 2"]
        ] 
        df = pd.DataFrame(data, columns=["id", "col1", "col2"])
        df.to_excel(file_path, sheet_name="sheet1", index=False)

        yield file_path


        







