import pytest
from contextlib import contextmanager
from typing import List
import pandas as pd
from tests.create_temp_files_context_managers import create_temp_file
from .sheet_fixtures import *

# autouse because all tests need this mytb_excel created for sure.
@pytest.fixture(autouse=True)
def created_mytb_excel_file(mytb_df, file_version_dir_tests):

    FNAME = "mytb"

    with create_temp_file(file_version_dir_tests=file_version_dir_tests, file_name=FNAME+".xlsx") as file_path:

        with pd.ExcelWriter(file_path, engine='openpyxl', mode='w') as writer:
            mytb_df.to_excel(writer, index=False)

        yield


@pytest.fixture(autouse=True)
def created_lock_excel_file( file_version_dir_tests): # simulates creating lock file. should be ignored.

    with create_temp_file(file_version_dir_tests=file_version_dir_tests, file_name="~$blah.xlsx") as file_path:

        yield
