import pytest
from contextlib import contextmanager
from typing import List
import pandas as pd
from ..common_fixtures import create_file
from .sheet_fixtures import *

# autouse because all tests need this mytb_excel created for sure.
@pytest.fixture(autouse=True)
def created_mytb_excel_file(mytb_df, file_version_dir_tests):

    FNAME = "mytb"

    with create_file(file_version_dir_tests=file_version_dir_tests, file_name=FNAME+".xlsx") as file_path:
        mytb_df.to_excel(file_path, index=False)



@contextmanager
def create_excel_based_on_sheets(sheets: List[Sheet], file_name, file_version_dir_tests):

    # Create a temporary file with the name file_name + '.xlsx'
    with create_file(file_version_dir_tests=file_version_dir_tests, file_name=file_name+".xlsx") as file_path:
        with pd.ExcelWriter(file_path, engine='openpyxl', mode='w') as writer:
            for s in sheets:
                s.sheet_df.to_excel(writer, sheet_name=s.view_info.name, index=False)

        yield {file_name: sheets}


@pytest.fixture
def created_excel_file_path_file1(sheet_view1_file1, sheet_view2_file1, file_version_dir_tests, file1_name):

    with create_excel_based_on_sheets([sheet_view1_file1, sheet_view2_file1], file1_name, file_version_dir_tests) as f:
        # subprocess.run(["python", "myprint.py", "file_version_dir_tests/file1.xlsx"], check=True)
        yield f


@pytest.fixture
def created_excel_file_path_file2(sheet_view3_file2, file_version_dir_tests, file2_name):

    with create_excel_based_on_sheets([sheet_view3_file2], file2_name, file_version_dir_tests) as f:
        yield f


@pytest.fixture
def created_excel_file_path_file3(sheet_view4_file3, file_version_dir_tests, file3_name):

    with create_excel_based_on_sheets([sheet_view4_file3], file3_name, file_version_dir_tests) as f:
        yield f


@pytest.fixture 
def sheet_fixture_dict(created_excel_file_path_file1, created_excel_file_path_file2, created_excel_file_path_file3):
    yield created_excel_file_path_file1 | created_excel_file_path_file2 | created_excel_file_path_file3
