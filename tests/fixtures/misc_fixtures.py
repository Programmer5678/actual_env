import pytest
import pandas as pd
from contextlib import contextmanager

# Directory used specifically for storing test-related file versions
@pytest.fixture
def file_version_dir_tests():
    return "file_version_dir_tests"

@pytest.fixture(scope="session")
def share_folder():
    return "Z:/sharefolder"

#mytb_df for tests
@pytest.fixture(scope="session")
def mytb_df():

    cols = ['עמודה 1'] + [('col' + str(i)) for i in range(2,9)]  # the (non-id) cols are col1,col2,...col8
    ids = [('id' + str(i)) for i in range(1,9)]   # ids 1 to 8

    mytb_df_data = [
         [id_num] + [cols[col_num-1] + ids[id_num-1]  # id_num = X , col_num = Y --> contents idXcolY
         for col_num in range(1,9)]
         for id_num in range(1,9)]

    mytb_df_data[3][5] = ''  # column 4 id 3 is NOT 'id3col4' rather '' for testing purposes.

    mytb_df_columns = ['id'] + cols  
    mytb_df = pd.DataFrame(mytb_df_data, columns=mytb_df_columns)  # create dataframe from this list of lists

    return mytb_df


@pytest.fixture(scope="session")
def file1_name():
    return "file1"

@pytest.fixture(scope="session")
def file2_name():
    return "file2"

@pytest.fixture(scope="session")
def file3_name():
    return "file3"


