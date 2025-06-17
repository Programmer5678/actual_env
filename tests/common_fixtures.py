import pytest
import os
import pandas as pd
from contextlib import contextmanager

# Directory used specifically for storing test-related file versions
@pytest.fixture
def file_version_dir_tests():
    return "file_version_dir_tests"


#mytb_df for tests
@pytest.fixture
def mytb_df():

    cols = [('col' + str(i)) for i in range(1,9)]  # the (non-id) cols are col1,col2,...col8
    ids = [('id' + str(i)) for i in range(1,9)]   # ids 1 to 8

    mytb_df_data = [
         [id_num] + [cols[col_num-1] + ids[id_num-1]  # id_num = X , col_num = Y --> contents idXcolY
         for col_num in range(1,9)]
         for id_num in range(1,9)]

    mytb_df_data[3][5] = ''  # column 4 id 3 is NOT 'id3col4' rather '' for testing purposes.

    mytb_df_columns = ['id'] + cols  
    mytb_df = pd.DataFrame(mytb_df_data, columns=mytb_df_columns)  # create dataframe from this list of lists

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

        print("\n\n\ncreating", file_path, "\n\n\n")

        fileObject.close()  # Immediately close it to allow external write (e.g., by pandas)
        yield file_path
    finally:
        # Ensure the file is closed before cleanup
        if fileObject and not fileObject.closed:
            fileObject.close()

        # Remove the file after the test (commented out for now)
        if os.path.exists(file_path):
            os.remove(file_path)
            print("\n\n\nremoving", file_path,  "\n\n\n")
