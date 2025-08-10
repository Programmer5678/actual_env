import pytest
from typing import List
import copy
from .sheet_classes import Sheet, ExcelSheetBundle


@pytest.fixture
def sheet_view1_no_file_attached(view1, mytb_df):
    return Sheet(view1, mytb_df)

@pytest.fixture
def sheet_view2_no_file_attached(view2, mytb_df):
    return Sheet(view2, mytb_df)

@pytest.fixture
def sheet_view3_no_file_attached(view3, mytb_df):
    return Sheet(view3, mytb_df)

@pytest.fixture
def sheet_view4_no_file_attached(view4, mytb_df):
    return Sheet(view4, mytb_df)


def attach_file_to_sheet(obj: Sheet, file_name):
    res = copy.deepcopy(obj)
    res.set_file_sheet_belongs_to(file_name)
    return res


@pytest.fixture
def sheet_view1_file1(sheet_view1_no_file_attached, file1_name):
    return attach_file_to_sheet(sheet_view1_no_file_attached, file1_name)

@pytest.fixture
def sheet_view2_file1(sheet_view2_no_file_attached, file1_name):
    return attach_file_to_sheet(sheet_view2_no_file_attached, file1_name)

@pytest.fixture
def sheet_view3_file2(sheet_view3_no_file_attached, file2_name):
    return attach_file_to_sheet(sheet_view3_no_file_attached, file2_name)

@pytest.fixture
def sheet_view4_file3(sheet_view4_no_file_attached, file3_name):
    return attach_file_to_sheet(sheet_view4_no_file_attached, file3_name)




# @pytest.fixture
# def sheet_view1_no_file_attached_change_1_5(sheet_view1_no_file_attached):
#     res = copy.deepcopy(sheet_view1_no_file_attached)
#     res.sheet_df.loc[res.sheet_df['id'] == 1, 'col5'] = 'CHANGE'
#     return res


@pytest.fixture
def all_sheets_fixture(sheet_view1_file1, sheet_view2_file1, sheet_view3_file2, sheet_view4_file3):
    return ExcelSheetBundle([sheet_view1_file1, sheet_view2_file1, sheet_view3_file2, sheet_view4_file3])
