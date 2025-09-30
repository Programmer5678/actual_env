import pytest
from backend.view_info import ViewInfo
from ..view_name_constants import VIEW1_NAME, VIEW2_NAME, VIEW3_NAME, VIEW4_NAME

@pytest.fixture(scope="session")
def view1(file1_name):
    # view1 = ids = 6, 1, 4 in this order cols = 5, 1, 2 → file_name = file1
    return ViewInfo.create_with_decoded_name(
        decoded_name=VIEW1_NAME,
        file_name=file1_name,
        ids=[6, 1, 4],
<<<<<<< HEAD
        col_names=["id", "col5", "עמודה 1", "col2"]
=======
        decoded_col_names=["id", "col5", "col1", "col2"]
>>>>>>> master
    )

@pytest.fixture(scope="session")
def view2(file1_name):
    # view2 = ids = 1, 6, 7 in this order cols = 1, 2, 3 → file_name = file1
    return ViewInfo.create_with_decoded_name(
        decoded_name=VIEW2_NAME,
        file_name=file1_name,
        ids=[1, 6, 7],
<<<<<<< HEAD
        col_names=["id", "עמודה 1", "col2", "col3"]
=======
        decoded_col_names=["id", "col1", "col2", "col3"]
>>>>>>> master
    )

@pytest.fixture(scope="session")
def view3(file2_name):
    # View3 =  ids 1, 4, 8  cols = 1, 2, 5, 8 → file_name = file2
    return ViewInfo.create_with_decoded_name(
        decoded_name=VIEW3_NAME,
        file_name=file2_name,
        ids=[1, 4, 8],
<<<<<<< HEAD
        col_names=["id", "עמודה 1", "col2", "col5", "col8"]
=======
        decoded_col_names=["id", "col1", "col2", "col5", "col8"]
>>>>>>> master
    )

@pytest.fixture(scope="session")
def view4(file3_name):
    # View4 = ids = None cols = 1 → file_name = file3
    return ViewInfo.create_with_decoded_name(
        decoded_name="view4",
        file_name=file3_name,
        ids=[],
<<<<<<< HEAD
        col_names=["id", "עמודה 1"]
=======
        decoded_col_names=["id", "col1"]
>>>>>>> master
    )
