import copy
import os
import sys
from contextlib import contextmanager

import pandas as pd
import pytest
from fastapi import status

from ..common_fixtures import create_file
from .assert_request_worked_as_expected import assert_request_worked_as_expected, assert_request_succeeded_as_expected
from .context_managers import create_excel_files_based_on_all_sheets
from tests.changes_from_default_excels import (
    AllChangesFromDefaultExcels,
    ChangeFromDefaultExcel,
    ExpectedChangesInExcelsAfterUpdateDB,
)
from tests.test_function_helpers.db_consistent import assert_db_consistent
from tests.test_function_helpers.db_matches_sheet_fixtures import assert_match_sheet_fixtures_db
from tests.test_function_helpers.excels_match_sheet_fixtures import assert_match_sheet_fixtures_files
from tests.file_related_fixtures.sheet_fixtures import ExcelSheetBundle, Sheet
from .test_state_class import SimpleChangesTestState
from ..view_name_constants import VIEW1_NAME, VIEW2_NAME, VIEW3_NAME, VIEW4_NAME

from api.models.schemas import UpdateIdsSheet, ChangeIdsResponse
from typing import Callable, Optional, List, Literal, Dict


from tests.conftest import ContextForTests


def run_api_test(
    test_context: ContextForTests, 
    excel_sheets_for_context: List[Sheet], #request stuff 
    api_method: Literal["post", "put"], #request stuff
    api_url: str, #request stuff 
    payload: Optional[dict | list] = None, # request stuff - which argument we are passing - calculated using the sheet_updates_for_api but more "direct"
    #thinking of this - we can lump sheet_updates_for_api as logically part of the request. i mean like these stuff are everything we use for the "request"
    # input + dependencies
    expected_error_status_code: Optional[int] = None, #response validation stuff
    expected_success_status_code: int = status.HTTP_200_OK, #response validation stuff 
    expected_final_sheets: Optional[List[Sheet]] = None, #response validation stuff
    assert_response_fn: Optional[Callable] = None #response validation stuff

    #all inputs can be lumped into test context, request stuff and response stuff /
):
    """
    Generalized test runner for any API endpoint that follows this pattern:
    
    - Prepare Excel files → run API request → assert response → assert DB state.
    
    Parameters:
    - excel_sheets_for_context: The sheets to use when creating Excel files for this test.
    - api_method: 'post' or 'put'
    - api_url: endpoint URL to hit
    - payload: payload to send in the request (dict or list of dicts)
    - expected_error_status_code: If provided → test expects an error with this status code.
    - expected_success_status_code: Expected success code (defaults to 200 OK).
    - expected_final_sheets: The expected final state of the sheets after the request.
    - assert_response_fn: Optional callback to do extra assertions on the API response.
    """
    with create_excel_files_based_on_all_sheets(excel_sheets_for_context, test_context.file_version_dir_tests):
        
        with mute_stdout():
            if api_method == "post":
                response = test_context.client.post(api_url, json=payload)
            else:
                response = test_context.client.put(api_url, json=payload)

        # If error is expected, assert error status code and stop
        if expected_error_status_code:
            assert response.status_code == expected_error_status_code
            return

        # Assert success status code
        assert response.status_code == expected_success_status_code

        # Optional extra checks on response content
        if assert_response_fn:
            assert_response_fn(response)

        # Final check: DB state matches expectations
        assert_request_succeeded_as_expected(
            response,
            expected_success_status_code,
            test_context.cursor_with_all_views,
            expected_final_sheets,
            test_context.file_version_dir_tests
        )

def run_update_ids_test(
    test_context: ContextForTests,
    sheet_updates_for_api: List[UpdateIdsSheet], # response stuff 
    url: str, #request stuff
    method: Literal["post", "put"], # request stuff
    compute_ids_changes_fn: Callable, #this is the compute ids class --> this part computes the update ids --> later used to calculate the expected ids
    # we can lump all the calculate expected stuff inside a class method to make it clear we are calculting the expected response
    should_error_on_duplicates: bool = False, #error on duplicates - response validation part 
    compute_ids_changes_kwargs: Optional[dict] = None, #this is the compute ids class --> this part is args in compute_ids_changes_fn
    payload: Optional[dict | list] = None,    # the response validation here is completely differnet then in run_api_tests...like not one single argument.
    # because all of what we are doing in this function is calculate the correct response validation no?
    # ABSOLUTELY. so we can create a function that take these 3 in and calcs the response validation required which should match the response validation class
    # in run_api_test! so this function can be a 2
):
    """
    Generalized test runner for any 'update_ids' type API.
    
    It converts sheet_updates_for_api → ids_changes, builds expected state,
    runs the request, and asserts response + DB state.
    
    Parameters:
    - sheet_updates_for_api: list of UpdateIdsSheet objects (input to API)
    - url: API endpoint URL (e.g. '/change_ids' or '/add_ids')
    - method: 'post' or 'put'
    - compute_ids_changes_fn: function to compute actual ids_changes from sheet_updates_for_api
    - should_error_on_duplicates: if True, expects 422 error if duplicate IDs are detected
    - compute_ids_changes_kwargs: extra kwargs for compute_ids_changes_fn
    """
    compute_ids_changes_kwargs = compute_ids_changes_kwargs or {}

    # Compute the actual ID changes for this request
    ids_changes = compute_ids_changes_fn(
        sheet_updates_for_api, 
        test_context.cursor_with_all_views, 
        **compute_ids_changes_kwargs
    )

    # Determine if this request should result in error (422) due to duplicates
    expected_error_status_code = (
        status.HTTP_422_UNPROCESSABLE_ENTITY
        if (should_error_on_duplicates and does_contain_duplicates(ids_changes))
        else None
    )

    # Compute expected mytb_df after this request
    expected_mytb_df = compute_expected_mytb_df(test_context.mytb_df, ids_changes)

    # Compute expected sheets after request
    expected_all_sheets_after_request = get_expected_sheets_after_change_ids_request(
        update_table_df(test_context.all_sheets_fixture, expected_mytb_df),
        ids_changes
    )

    # Define extra checks on API response (parse and verify ChangeIdsResponse)
    def assert_response_fn(response):
        parsed = ChangeIdsResponse(**response.json())
        assert parsed

        response_info = response.json()["updated_ids_info"]
        assert_change_ids_sheet_match_response_info(ids_changes, response_info)

    # Run the full test
    run_api_test(
        test_context=test_context,
        excel_sheets_for_context=test_context.all_sheets_fixture,
        api_method=method,
        api_url=url,
        payload=payload,
        expected_error_status_code=expected_error_status_code,
        expected_success_status_code=status.HTTP_200_OK,
        expected_final_sheets=expected_all_sheets_after_request,
        assert_response_fn=assert_response_fn
    )


# def test_simple_changes(test_context: ContextForTests, changes_from_default):
#     """
#     Test a simple set of changes via /update_db API.

#     It builds the test state (expected sheets + input sheets),
#     runs /update_db, and asserts the system behaves as expected.
#     """
#     state = SimpleChangesTestState(test_context.all_sheets_fixture, changes_from_default)

#     run_api_test(
#         test_context=test_context,
#         excel_sheets_for_context=state.all_sheets_after_implementing_changes,
#         api_method="put",
#         api_url="/update_db",
#         expected_error_status_code=state.expected_error,
#         expected_success_status_code=status.HTTP_204_NO_CONTENT,
#         expected_final_sheets=state.expected_all_sheets_after_request
#     )




@contextmanager
def mute_stdout():
    saved_stdout = sys.stdout
    sys.stdout = open(os.devnull, 'w')
    try:
        yield
    finally:
        sys.stdout.close()
        sys.stdout = saved_stdout



# Simple no change — default state
simple_no_change = AllChangesFromDefaultExcels({})  
# No changes at all. the sheets are the default vanilla sheet_view1_file1, sheet_view2_file1, sheet_view3_file2, sheet_view4_file3 
# - so the files exact same as db --> so simulate no changes sinse last update_db()

# Changing a cell visible in one view — simplest change
simple_single_cell_change = AllChangesFromDefaultExcels({
    ChangeFromDefaultExcel(id=1, col_name="col5", sheet_name=VIEW1_NAME, cell_value="CHANGE")
})

# Changing same cell multiple sheets of same file — view1 and view2 of file1
multi_sheet_same_file_change = AllChangesFromDefaultExcels({
    ChangeFromDefaultExcel(id=1, col_name="col1", sheet_name=VIEW1_NAME, cell_value="CHANGE"),
    ChangeFromDefaultExcel(id=1, col_name="col1", sheet_name=VIEW2_NAME, cell_value="CHANGE"),
})


# Duplicate case of multi sheet same file (kept for exact 14 test cases)
multi_sheet_same_file_change_duplicate = AllChangesFromDefaultExcels({
    ChangeFromDefaultExcel(id=1, col_name="col1", sheet_name=VIEW1_NAME, cell_value="CHANGE"),
    ChangeFromDefaultExcel(id=1, col_name="col1", sheet_name=VIEW2_NAME, cell_value="CHANGE"),
})


# Changing same cell everywhere
change_everywhere = AllChangesFromDefaultExcels({
    ChangeFromDefaultExcel(id=1, col_name="col1", sheet_name=VIEW1_NAME, cell_value="CHANGE"),
    ChangeFromDefaultExcel(id=1, col_name="col1", sheet_name=VIEW2_NAME, cell_value="CHANGE"),
    ChangeFromDefaultExcel(id=1, col_name="col1", sheet_name=VIEW3_NAME, cell_value="CHANGE"),
})

# Changing multiple cells at same time
multi_cell_change = AllChangesFromDefaultExcels({
    ChangeFromDefaultExcel(id=1, col_name="col5", sheet_name=VIEW1_NAME, cell_value="CHANGE"),
    ChangeFromDefaultExcel(id=1, col_name="col1", sheet_name=VIEW3_NAME, cell_value="CHANGE"),
})

# Changing to Hebrew
hebrew_change = AllChangesFromDefaultExcels({
    ChangeFromDefaultExcel(id=1, col_name="col1", sheet_name=VIEW3_NAME, cell_value="שינוי"),
})

# Changing to blank (deleting a cell)
blank_change = AllChangesFromDefaultExcels({
    ChangeFromDefaultExcel(id=1, col_name="col1", sheet_name=VIEW3_NAME, cell_value=""),
})

# Changing from blank to "CHANGE"
from_blank_to_value = AllChangesFromDefaultExcels({
    ChangeFromDefaultExcel(id=4, col_name="col5", sheet_name=VIEW1_NAME, cell_value="CHANGE"),
})

# Extra spaces in cell — should be consistent and return success
extra_spaces_in_cell = AllChangesFromDefaultExcels({
    ChangeFromDefaultExcel(id=1, col_name="col1", sheet_name=VIEW1_NAME, cell_value="        CHANGE          "),
    ChangeFromDefaultExcel(id=1, col_name="col1", sheet_name=VIEW2_NAME, cell_value="CHANGE"),
})

# Inconsistent changes — 409 conflict
inconsistent_conflict_1 = AllChangesFromDefaultExcels({
    ChangeFromDefaultExcel(id=1, col_name="col1", sheet_name=VIEW1_NAME, cell_value="CHANGE"),
    ChangeFromDefaultExcel(id=1, col_name="col1", sheet_name=VIEW3_NAME, cell_value="שינוי"),
})

# Inconsistent changes — 409 conflict + change everywhere
inconsistent_conflict_everywhere = AllChangesFromDefaultExcels({
    ChangeFromDefaultExcel(id=1, col_name="col1", sheet_name=VIEW1_NAME, cell_value="CHANGE"),
    ChangeFromDefaultExcel(id=1, col_name="col1", sheet_name=VIEW2_NAME, cell_value="CHANGE"),
    ChangeFromDefaultExcel(id=1, col_name="col1", sheet_name=VIEW3_NAME, cell_value="שינוי"),
})

# Inconsistent changes — 409 conflict + change everywhere + change to blank
inconsistent_conflict_blank = AllChangesFromDefaultExcels({
    ChangeFromDefaultExcel(id=1, col_name="col1", sheet_name=VIEW1_NAME, cell_value="CHANGE"),
    ChangeFromDefaultExcel(id=1, col_name="col1", sheet_name=VIEW2_NAME, cell_value="CHANGE"),
    ChangeFromDefaultExcel(id=1, col_name="col1", sheet_name=VIEW3_NAME, cell_value=""),
})

# Inconsistent changes — 409 conflict + different cells
inconsistent_conflict_different_cells = AllChangesFromDefaultExcels({
    ChangeFromDefaultExcel(id=4, col_name="col5", sheet_name=VIEW1_NAME, cell_value="CHANGE"),
    ChangeFromDefaultExcel(id=4, col_name="col5", sheet_name=VIEW3_NAME, cell_value="CHANGE2"),
})

@pytest.mark.parametrize("changes_from_default", [
    simple_no_change,
    simple_single_cell_change,
    multi_sheet_same_file_change,
    multi_sheet_same_file_change_duplicate,  
    change_everywhere,
    multi_cell_change,
    hebrew_change,
    blank_change,
    from_blank_to_value,
    extra_spaces_in_cell,
    inconsistent_conflict_1,
    inconsistent_conflict_everywhere,
    inconsistent_conflict_blank,
    inconsistent_conflict_different_cells,
])
def test_simple_changes(test_context: ContextForTests, changes_from_default):
    """
    Test a simple set of changes via /update_db API.

    It builds the test state (expected sheets + input sheets),
    runs /update_db, and asserts the system behaves as expected.
    """
    state = SimpleChangesTestState(test_context.all_sheets_fixture, changes_from_default)

    run_api_test(
        test_context=test_context,
        excel_sheets_for_context=state.all_sheets_after_implementing_changes,
        api_method="put",
        api_url="/update_db",
        expected_error_status_code=state.expected_error,
        expected_success_status_code=status.HTTP_204_NO_CONTENT,
        expected_final_sheets=state.expected_all_sheets_after_request
    )



def assert_request_worked_as_expected(response, success_status_code, cursor_with_all_views, state, file_version_dir_tests):
    if state.expected_error:
        assert_request_failed_as_expected(response, state.expected_error)
        return

    assert_request_succeeded_as_expected(
        response,
        status.HTTP_204_NO_CONTENT,
        cursor_with_all_views,
        state.expected_all_sheets_after_request,
        file_version_dir_tests
    )


# check if all keys in subdict are in dict and all values in subdict match dict
def is_subdict(a, b):
    return all(k in b and v == b[k] for k, v in a.items())



# Create a deep copy of the sheets and apply the id changes
def get_expected_sheets_after_change_ids_request(all_sheets_fixture: ExcelSheetBundle, ids_changes: List[UpdateIdsSheet]):
    # Deep copy so we can simulate changes without affecting the original
    expected_all_sheets_after_request = copy.deepcopy(all_sheets_fixture)

    # For each change: apply the new ids to the matching sheet in the copy
    for c in ids_changes:
        expected_all_sheets_after_request.get_sheet_(c.view_name).change_ids(c.ids)

    # Return the modified sheets
    return expected_all_sheets_after_request


# Assert that each UpdateIdsSheet (input) matches the corresponding response_info element
# The response_info contains slightly more than the input (also adds file_name, etc.)
def assert_change_ids_sheet_match_response_info(ids_changes: List[UpdateIdsSheet], response_info: List[Dict]):
    # Lengths must match (1 response per input)
    assert len(response_info) == len(ids_changes)

    # For each item: check that all keys/values in the input also appear in the response_info
    for i in range(len(response_info)):
        # Convert input object to dict, and check that it's a subdict of the response
        assert is_subdict(ids_changes[i].model_dump(), response_info[i])


def does_contain_duplicates(ids_changes : List[UpdateIdsSheet] ):
    for c in ids_changes:
        if len(set(c.ids) ) < len(c.ids): #contains dups
            return True 

    return False












import pandas as pd

def get_all_ids_in_change(ids_changes) -> set:
    """
    Extract all unique IDs present in the list of UpdateIdsSheet objects.

    Args:
        ids_changes: List of UpdateIdsSheet instances containing ids and view_names.

    Returns:
        A set of all unique ids found in ids_changes.
    """
    all_ids = set()
    for change in ids_changes:
        all_ids.update(change.ids)
    return all_ids


def get_new_ids_to_add(mytb_df: pd.DataFrame, all_ids_in_change: set) -> set:
    """
    Determine which IDs from the changes are not yet present in the existing DataFrame.

    Args:
        mytb_df: Original DataFrame containing existing rows with an "id" column.
        all_ids_in_change: Set of IDs from the change requests.

    Returns:
        A set of IDs that are in all_ids_in_change but missing from mytb_df.
    """
    all_ids_df = set(mytb_df["id"])
    return all_ids_in_change - all_ids_df


def build_rows_with_ids(new_ids: set, column_names) -> pd.DataFrame:
    """
    Construct a DataFrame with one empty row per new ID, filling only the "id" column.

    Args:
        new_ids: Set of new IDs to add as rows.
        column_names: Iterable of column names for the DataFrame.

    Returns:
        A DataFrame containing rows with only the "id" set, other columns as ''.
    """
    empty_row_template =  { k : '' for k in column_names}
    rows = []
    for id in new_ids:
        row = empty_row_template.copy()
        row["id"] = id
        rows.append(row)
    return pd.DataFrame(rows)



def compute_expected_mytb_df(mytb_df: pd.DataFrame, ids_changes) -> pd.DataFrame:
    """
    Return the expected DataFrame after applying changes.

    This function:
    - Extracts all unique IDs from the changes.
    - Finds which of these IDs are not already in the existing DataFrame.
    - Creates empty rows for those new IDs (only "id" populated).
    - Concatenates the new rows to the original DataFrame and returns the result.

    Args:
        mytb_df: The original DataFrame representing the current state.
        ids_changes: List of UpdateIdsSheet instances describing requested ID changes.

    Returns:
        A new DataFrame including all original rows plus rows for new IDs added.
    """
    all_ids_in_change = get_all_ids_in_change(ids_changes)
    new_ids_mytb = get_new_ids_to_add(mytb_df, all_ids_in_change)
    new_rows_df = build_rows_with_ids(new_ids_mytb, mytb_df.columns)

    expected_mytb_df = pd.concat(
        [mytb_df, new_rows_df],
        ignore_index=True
    )
    return expected_mytb_df





def update_table_df(all_sheets_fixture: ExcelSheetBundle, expected_mytb_df: pd.DataFrame) -> ExcelSheetBundle:
    """
    Return a new ExcelSheetBundle where each Sheet has its table_df replaced with expected_mytb_df.
    
    Args:
        all_sheets_fixture: The original ExcelSheetBundle containing the Sheets.
        expected_mytb_df: The new DataFrame to assign as table_df to each Sheet.

    Returns:
        A new ExcelSheetBundle with updated Sheets.
    """
    updated_bundle = ExcelSheetBundle(
        [Sheet(s.view_info, expected_mytb_df) for s in all_sheets_fixture.get_all_sheets()]
    )
    return updated_bundle









def run_update_ids_test(
    test_context: ContextForTests,
    sheet_updates_for_api: List[UpdateIdsSheet], # response stuff 
    url: str, #request stuff
    method: Literal["post", "put"], # request stuff
    compute_ids_changes_fn: Callable, #this is the compute ids class --> this part computes the update ids --> later used to calculate the expected ids
    # we can lump all the calculate expected stuff inside a class method to make it clear we are calculting the expected response
    should_error_on_duplicates: bool = False, #error on duplicates - response validation part 
    compute_ids_changes_kwargs: Optional[dict] = None, #this is the compute ids class --> this part is args in compute_ids_changes_fn
    payload: Optional[dict | list] = None, 
    # request stuff - which argument we are passing - calculated using the sheet_updates_for_api but more "direct"
    # the response validation here is completely differnet then in run_api_tests...like not one single argument.
    # because all of what we are doing in this function is calculate the correct response validation no?
    # ABSOLUTELY. so we can create a function that take these 3 in and calcs the response validation required which should match the response validation class
    # in run_api_test! so this function can be a 2
):
    """
    Generalized test runner for any 'update_ids' type API.
    
    It converts sheet_updates_for_api → ids_changes, builds expected state,
    runs the request, and asserts response + DB state.
    
    Parameters:
    - sheet_updates_for_api: list of UpdateIdsSheet objects (input to API)
    - url: API endpoint URL (e.g. '/change_ids' or '/add_ids')
    - method: 'post' or 'put'
    - compute_ids_changes_fn: function to compute actual ids_changes from sheet_updates_for_api
    - should_error_on_duplicates: if True, expects 422 error if duplicate IDs are detected
    - compute_ids_changes_kwargs: extra kwargs for compute_ids_changes_fn
    """
    compute_ids_changes_kwargs = compute_ids_changes_kwargs or {}

    # Compute the actual ID changes for this request
    ids_changes = compute_ids_changes_fn(
        sheet_updates_for_api, 
        test_context.cursor_with_all_views, 
        **compute_ids_changes_kwargs
    )

    # Determine if this request should result in error (422) due to duplicates
    expected_error_status_code = (
        status.HTTP_422_UNPROCESSABLE_ENTITY
        if (should_error_on_duplicates and does_contain_duplicates(ids_changes))
        else None
    )

    # Compute expected mytb_df after this request
    expected_mytb_df = compute_expected_mytb_df(test_context.mytb_df, ids_changes)

    # Compute expected sheets after request
    expected_all_sheets_after_request = get_expected_sheets_after_change_ids_request(
        update_table_df(test_context.all_sheets_fixture, expected_mytb_df),
        ids_changes
    )

    # Define extra checks on API response (parse and verify ChangeIdsResponse)
    def assert_response_fn(response):
        parsed = ChangeIdsResponse(**response.json())
        assert parsed

        response_info = response.json()["updated_ids_info"]
        assert_change_ids_sheet_match_response_info(ids_changes, response_info)

    # Run the full test
    run_api_test(
        test_context=test_context,
        excel_sheets_for_context=test_context.all_sheets_fixture,
        api_method=method,
        api_url=url,
        payload=payload,
        expected_error_status_code=expected_error_status_code,
        expected_success_status_code=status.HTTP_200_OK,
        expected_final_sheets=expected_all_sheets_after_request,
        assert_response_fn=assert_response_fn
    )



















# Define test cases for parameterize
change_ids_test_cases = [

    # T1: ChangeIds view1 to 1 2 3 4 5 6
    pytest.param([
        UpdateIdsSheet(ids=[1, 2, 3, 4, 5, 6], view_name=VIEW1_NAME)
    ], id="T1_basic_change_view1"),

    # T2: ChangeIds view2 to 8, 4, 1 (same ids)
    pytest.param([
        UpdateIdsSheet(ids=[8, 4, 1], view_name=VIEW2_NAME)
    ], id="T2_basic_change_view2"),

    # T3: ChangeIds view4 from empty → 4,5
    pytest.param([
        UpdateIdsSheet(ids=[4, 5], view_name=VIEW4_NAME)
    ], id="T3_add_ids_to_empty"),

    # T4: ChangeIds view1 to empty []
    pytest.param([
        UpdateIdsSheet(ids=[], view_name=VIEW1_NAME)
    ], id="T4_clear_sheet"),

    # T5: Multiple changes (view1→[], view2→8,4,1, view4→4,5)
    pytest.param([
        UpdateIdsSheet(ids=[], view_name=VIEW1_NAME),
        UpdateIdsSheet(ids=[8, 4, 1], view_name=VIEW2_NAME),
        UpdateIdsSheet(ids=[4, 5], view_name=VIEW4_NAME)
    ], id="T5_multiple_changes"),

    # T6: Add id not in table (view3→1,10)
    pytest.param([
        UpdateIdsSheet(ids=[1, 10], view_name=VIEW3_NAME)
    ], id="T6_add_nonexistent_id_one_sheet"),

    # T7: Add same nonexistent id in 2 sheets (id=10)
    pytest.param([
        UpdateIdsSheet(ids=[10], view_name=VIEW1_NAME),
        UpdateIdsSheet(ids=[10], view_name=VIEW2_NAME)
    ], id="T7_add_same_nonexistent_id_multiple_sheets"),

    # T8: Add different nonexistent ids in 2 sheets
    pytest.param([
        UpdateIdsSheet(ids=[10], view_name=VIEW1_NAME),
        UpdateIdsSheet(ids=[11], view_name=VIEW2_NAME)
    ], id="T8_add_different_nonexistent_ids"),

    # T9: Invalid change — duplicates in same sheet
    pytest.param([
        UpdateIdsSheet(ids=[1, 1], view_name=VIEW1_NAME)
    ], id="T9_invalid_duplicates"),

    # T10: Mixed valid/invalid (view1 invalid, view2 valid)
    pytest.param([
        UpdateIdsSheet(ids=[1, 1], view_name=VIEW1_NAME),
        UpdateIdsSheet(ids=[5], view_name=VIEW2_NAME)
    ], id="T10_mixed_valid_invalid"),

    # T11: Reorder existing ids
    pytest.param([
        UpdateIdsSheet(ids=[4, 1, 6], view_name=VIEW1_NAME)
    ], id="T11_reorder_ids"),

    # T12: Stress test — large number of ids (view4)
    pytest.param([
        UpdateIdsSheet(ids=list(range(1, 151)), view_name=VIEW4_NAME)
    ], id="T12_large_number_of_ids"),

    # T14: Same ids in multiple views (cross-view duplicates allowed?)
    pytest.param([
        UpdateIdsSheet(ids=[1, 2, 3], view_name=VIEW1_NAME),
        UpdateIdsSheet(ids=[1, 2, 3], view_name=VIEW2_NAME)
    ], id="T14_same_ids_multiple_views"),

    # T15: Empty change request (no sheets)
    pytest.param([], id="T15_empty_request"),
]
from view_info import ViewInfo

@pytest.mark.parametrize("ids_changes", change_ids_test_cases)
def test_change_ids(test_context: ContextForTests, ids_changes):
    run_update_ids_test(
        test_context,
        ids_changes,
        url="/change_ids",
        method="put",
        compute_ids_changes_fn=lambda x, cursor: x,
        should_error_on_duplicates=True, 
        payload = [x.model_dump() for x in ids_changes]
    )









# Define test cases for parameterize
remove_ids_test_cases = [

    # T1: Basic remove single id
    pytest.param([
        UpdateIdsSheet(ids=[1], view_name=VIEW1_NAME)
    ], id="T1_remove_single_id"),

    # T2: Multiple removes across sheets
    pytest.param([
        UpdateIdsSheet(ids=[1], view_name=VIEW1_NAME),
        UpdateIdsSheet(ids=[1], view_name=VIEW2_NAME)
    ], id="T2_remove_multiple_sheets"),

    # T3: Remove ids that aren't in sheet — should be fine
    pytest.param([
        UpdateIdsSheet(ids=[1, 2, 3, 4, 5], view_name=VIEW1_NAME)
    ], id="T3_remove_nonexistent_ids_in_sheet"),

    # T4: Remove ALL ids from a sheet
    pytest.param([
        UpdateIdsSheet(ids=[1, 4, 8], view_name=VIEW3_NAME)
    ], id="T4_remove_all_ids_in_sheet"),

    # T5: Remove nothing (empty list)
    pytest.param([
        UpdateIdsSheet(ids=[], view_name=VIEW3_NAME)
    ], id="T5_remove_nothing_from_non_empty_sheet"),

    # T6: Remove nothing from empty sheet
    pytest.param([
        UpdateIdsSheet(ids=[], view_name=VIEW4_NAME)
    ], id="T6_remove_nothing_from_empty_sheet"),

    # T7: Remove ids that aren't in sheet from empty sheet — should be fine
    pytest.param([
        UpdateIdsSheet(ids=[1, 2, 3], view_name=VIEW4_NAME)
    ], id="T7_remove_nonexistent_from_empty_sheet"),

    # T8: Remove ids that don't exist in table at all — should be fine
    pytest.param([
        UpdateIdsSheet(ids=[10], view_name=VIEW1_NAME)
    ], id="T8_remove_nonexistent_id_not_in_table"),

    # T9: Mixed — substantial remove + non-existent id + id in table but not in this sheet
    pytest.param([
        UpdateIdsSheet(ids=[10, 1, 5], view_name=VIEW1_NAME)
    ], id="T9_mixed_removal_ids"),

    # T10: Remove with duplicate ids — should be fine
    pytest.param([
        UpdateIdsSheet(ids=[1, 2, 1, 1, 3], view_name=VIEW1_NAME)
    ], id="T10_remove_with_duplicate_ids"),

    # T11: Remove ids from multiple sheets including one empty sheet
    pytest.param([
        UpdateIdsSheet(ids=[1, 4], view_name=VIEW1_NAME),
        UpdateIdsSheet(ids=[5, 6], view_name=VIEW2_NAME),
        UpdateIdsSheet(ids=[2], view_name=VIEW4_NAME)  # empty sheet
    ], id="T11_remove_multiple_sheets_including_empty"),

    # T12: Remove same id across multiple sheets (cross-view)
    pytest.param([
        UpdateIdsSheet(ids=[1], view_name=VIEW1_NAME),
        UpdateIdsSheet(ids=[1], view_name=VIEW2_NAME),
        UpdateIdsSheet(ids=[1], view_name=VIEW3_NAME)
    ], id="T12_remove_same_id_multiple_sheets"),

    # T13: Remove large batch of ids (stress test)
    pytest.param([
        UpdateIdsSheet(ids=list(range(1, 101)), view_name=VIEW1_NAME)
    ], id="T13_large_batch_remove"),

    # T14: Remove from all views — full system test
    pytest.param([
        UpdateIdsSheet(ids=[6, 1, 4], view_name=VIEW1_NAME),
        UpdateIdsSheet(ids=[1, 6, 7], view_name=VIEW2_NAME),
        UpdateIdsSheet(ids=[1, 4, 8], view_name=VIEW3_NAME),
        UpdateIdsSheet(ids=[1, 2], view_name=VIEW4_NAME)
    ], id="T14_remove_from_all_views"),

    # T15: Empty remove request (no sheets)
    pytest.param([], id="T15_empty_remove_request"),
]

add_ids_test_cases = [

    # T1: Add single id=7 to view1
    pytest.param([
        UpdateIdsSheet(ids=[7], view_name=VIEW1_NAME)
    ], id="T1_add_single_id_view1"),

    # T2: Add multiple ids=2,3,5 to view1
    pytest.param([
        UpdateIdsSheet(ids=[2, 3, 5], view_name=VIEW1_NAME)
    ], id="T2_add_multiple_ids_view1"),

    # T3: Add ids=1,4 to empty view4
    pytest.param([
        UpdateIdsSheet(ids=[1, 4], view_name=VIEW4_NAME)
    ], id="T3_add_ids_to_empty_view4"),

    # T4: Add nonexistent ids=10,11 to view1
    pytest.param([
        UpdateIdsSheet(ids=[10, 11], view_name=VIEW1_NAME)
    ], id="T4_add_nonexistent_ids_view1"),

    # T5: Add nonexistent ids=10,11 to view1 and view3 (same ids)
    pytest.param([
        UpdateIdsSheet(ids=[10, 11], view_name=VIEW1_NAME),
        UpdateIdsSheet(ids=[10, 11], view_name=VIEW3_NAME)
    ], id="T5_add_nonexistent_ids_two_sheets"),

    # T6: Add id exists=7 and id not exists=10 to view1
    pytest.param([
        UpdateIdsSheet(ids=[7, 10], view_name=VIEW1_NAME)
    ], id="T6_add_mixed_existing_and_new_id_view1"),

    # T7: Add mixed existing/nonexistent ids to multiple sheets
    pytest.param([
        UpdateIdsSheet(ids=[4, 112], view_name=VIEW1_NAME),
        UpdateIdsSheet(ids=[5, 100], view_name=VIEW2_NAME)
    ], id="T7_add_mixed_existing_and_new_ids_multiple_sheets"),

    # --- Negative / invalid tests ---

    # T8: Add duplicate ids in same sheet (should error)
    pytest.param([
        UpdateIdsSheet(ids=[5, 5, 7], view_name=VIEW1_NAME)
    ], id="T8_invalid_duplicate_ids_same_sheet"),

    # T9: Add duplicate ids across sheets (if disallowed)
    pytest.param([
        UpdateIdsSheet(ids=[8, 9], view_name=VIEW1_NAME),
        UpdateIdsSheet(ids=[8, 10], view_name=VIEW2_NAME)
    ], id="T9_invalid_duplicate_ids_across_sheets"),

    # T10: Add empty id list to a sheet (allowed)
    pytest.param([
        UpdateIdsSheet(ids=[], view_name=VIEW3_NAME)
    ], id="T10_add_empty_id_list"),

    # --- Subtle duplicates tests ---

    # T11: Add id=1 to view1 where id=1 already exists (should error)
    pytest.param([
        UpdateIdsSheet(ids=[1], view_name=VIEW1_NAME)
    ], id="T11_add_existing_id_to_same_view"),

    # T12: Add ids=[1, 10] to view1 (1 exists, 10 new) should error due to 1
    pytest.param([
        UpdateIdsSheet(ids=[1, 10], view_name=VIEW1_NAME)
    ], id="T12_add_mixed_existing_and_new_id_same_view"),

    # T13: Add id=5 to view1 and also to view2 (allowed if cross-view duplicates allowed)
    pytest.param([
        UpdateIdsSheet(ids=[5], view_name=VIEW1_NAME),
        UpdateIdsSheet(ids=[5], view_name=VIEW2_NAME)
    ], id="T13_add_existing_id_to_multiple_views"),

    # --- Order sensitivity tests ---

    # T14: Add new ids in reversed order to view1
    pytest.param([
        UpdateIdsSheet(ids=[1001, 1000, 1002], view_name=VIEW1_NAME)
    ], id="T14_add_new_ids_reversed_order"),

    # T15: Add new ids in mixed order to view2
    pytest.param([
        UpdateIdsSheet(ids=[2003, 2001, 2002], view_name=VIEW2_NAME)
    ], id="T15_add_new_ids_mixed_order"),

    # --- Stress test ---

    # T16: Add large number of new ids to view4 (3000 to 3100)
    pytest.param([
        UpdateIdsSheet(ids=list(range(3000, 3101)), view_name=VIEW4_NAME)
    ], id="T16_large_number_of_new_ids_added"),
]

from handle_ids import convert_what_to_add_to_what_to_change
@pytest.mark.parametrize("ids_additions", add_ids_test_cases)
# Full test: hit the API endpoint and check that response and Excel files match the expected state
def test_add_ids(test_context: ContextForTests, ids_additions):
    run_update_ids_test(
        test_context,
        ids_additions,
        url="/add_ids",
        method="post",
        compute_ids_changes_fn=convert_what_to_add_to_what_to_change,
        should_error_on_duplicates=True, 
        payload=[x.model_dump() for x in ids_additions]
    )






from handle_ids import remove_dups
@pytest.mark.parametrize("ids_changes_allow_dups", change_ids_test_cases)
def test_change_ids_allow_dups_in_input(test_context: ContextForTests, ids_changes_allow_dups):
    run_update_ids_test(
        test_context,
        ids_changes_allow_dups,
        url="/change_ids_allow_dups_in_input",
        method="put",
        compute_ids_changes_fn=lambda x, cursor: remove_dups(x), 
        payload=[x.model_dump() for x in ids_changes_allow_dups]
    )




from handle_ids import convert_what_to_add_to_what_to_change
@pytest.mark.parametrize("ids_additions_allow_dups", add_ids_test_cases)
# Full test: hit the API endpoint and check that response and Excel files match the expected state
def test_add_ids_allow_dups_in_input(test_context: ContextForTests, ids_additions_allow_dups):
    run_update_ids_test(
        test_context,
        ids_additions_allow_dups,
        url="/add_ids_allow_dups_in_input",
        method="put",
        compute_ids_changes_fn=convert_what_to_add_to_what_to_change,
        compute_ids_changes_kwargs={"remove_duplicates": True},
        payload=[x.model_dump() for x in ids_additions_allow_dups]

    )


from handle_ids import convert_what_to_remove_to_what_to_change
@pytest.mark.parametrize("ids_getting_removed", remove_ids_test_cases)
def test_remove_ids(test_context: ContextForTests, ids_getting_removed):
    run_update_ids_test(
        test_context,
        ids_getting_removed,
        url="/remove_ids",
        method="put",
        compute_ids_changes_fn=convert_what_to_remove_to_what_to_change,
        payload=[x.model_dump() for x in ids_getting_removed]

    )








































#this function:
# assert resposne is succcessful - 204
# makes sure db is consistent - the views in the views table exist as views
# makes sure directory contains the exact files that are in db
# makes sure files match fixtures
#       file names in dir are as expected from fixtures
#       file contents match fixtures
# makes sure db matches fixtures. both conntent and view count

# def test_perfect_files(client, cursor_with_all_views, all_sheets_fixture, file_version_dir_tests):

#     with create_excel_files_based_on_all_sheets(all_sheets_fixture , file_version_dir_tests):
    
#         response = client.put("/update_db")

#         if response.status_code != status.HTTP_204_NO_CONTENT:
#             print("\n\n\nresponse.json() = \n", response.json())

#         assert response.status_code == status.HTTP_204_NO_CONTENT
#         assert_db_consistent(cursor_with_all_views) # is the views table consistnet with the actual views

#         assert_match_sheet_fixtures_files( all_sheets_fixture , file_version_dir_tests) # do the sheet fixtures match the excels?


#         assert_match_sheet_fixtures_db(cursor_with_all_views, all_sheets_fixture.get_all_sheets() ) 
#         #make sure the sheet fixures match the views of database 





# @pytest.mark.parametrize( "changes_from_default_excels, changes"





























# def test_new_f(all_sheets_fixture):
#     print(all_sheets_fixture.files_dict, "\n\n\n", all_sheets_fixture.get_all_sheets(), "\n\n\n",  all_sheets_fixture.get_all_file_names() )
    
# def test_update_db(client):
#     assert client.put("/update_db").status_code == status.HTTP_204_NO_CONTENT

# def test_created_view(cursor_with_all_views):
#     cursor_with_all_views.execute("select * from views")
#     print(cursor_with_all_views.fetchall())
#     cursor_with_all_views.execute("select * from view1")
#     print(cursor_with_all_views.fetchall())
#     cursor_with_all_views.execute("select * from view2")
#     print(cursor_with_all_views.fetchall())
#     cursor_with_all_views.execute("select * from view3")
#     print(cursor_with_all_views.fetchall())
#     cursor_with_all_views.execute("select * from view4")
#     print(cursor_with_all_views.fetchall())

# def test_view1_df( view1_df ):
#     print("view1_df:\n", view1_df)

# def test_read_juan_file( created_excel_file_path_file1 ):
#     subprocess.run(["python", "myprint.py", created_excel_file_path_file1], check=True)

# def test_read_files_v2(created_sheet_fixture_dict):
#     subprocess.run(["python", "myprint.py", "file_version_dir_tests/file1.xlsx"], check=True)
#     subprocess.run(["python", "myprint.py", "file_version_dir_tests/file2.xlsx"], check=True)
#     subprocess.run(["python", "myprint.py", "file_version_dir_tests/file3.xlsx"], check=True)

# def test_created_mytb_excel_file(cursor, created_mytb_excel_file):
#     subprocess.run(["python", "myprint.py", "file_version_dir_tests/mytb.xlsx"], check=True)

# def test_created_table(cursor_with_created_mytb):
#     cursor_with_created_mytb.execute("""
#         SELECT
#             column_name,
#             data_type,
#             character_maximum_length,
#             is_nullable,
#             column_default
#         FROM
#             information_schema.columns
#         WHERE
#             table_name = 'mytb';
#     """)
#     print(cursor_with_created_mytb.fetchall())

#     cursor_with_created_mytb.execute("SELECT * FROM mytb;")
#     print(cursor_with_created_mytb.fetchall())




# @pytest.mark.parametrize("payload", [ 
#     ([{
#         "ids" : [7, 70, 5, 1, 3, 100],
#         "view_name" : VIEW1_NAME
#     }])
    
#     ])
# def test_change_ids(client, payload):
#     response = client.put("/change_ids" , json=payload )
#     assert response.status_code == status.HTTP_200_OK
    

# @pytest.mark.parametrize("payload", [ 
#     ([{
#         "ids" : [90],
#         "view_name" : VIEW1_NAME
#     }])
    
#     ])
# def test_add_idss(client, payload):
#     response = client.post("/add_ids", json=payload)
#     # print(response.json())
#     assert response.status_code == status.HTTP_200_OK


# @pytest.mark.parametrize("payload", [ 
#     ([{
#         "ids" : [7, 70, 5, 1, 3, 100, 7, 70, 5, 1, 3, 100],
#         "view_name" : VIEW1_NAME
#     }])
    
#     ])
# def test_change_ids_allow_dups_in_input(client, payload):
#     response = client.put("/change_ids_allow_dups_in_input", json=payload)
#     assert response.status_code == status.HTTP_200_OK


# @pytest.mark.parametrize("payload", [ 
#     ([{
#         "ids" : [90, 90,90,90, 70],
#         "view_name" : VIEW1_NAME
#     }])
    
#     ])
# def test_add_ids_allow_dups_in_input(client, payload):
#     response = client.put("/add_ids_allow_dups_in_input", json=payload)
#     assert response.status_code == status.HTTP_200_OK


# @pytest.mark.parametrize("payload", [ 
#     ([{
#         "ids" : [90, 100],
#         "view_name" : VIEW1_NAME
#     }])
    
#     ])
# def test_remove_ids(client, payload):
#     response = client.put("/remove_ids", json=payload)
#     assert response.status_code == status.HTTP_200_OK