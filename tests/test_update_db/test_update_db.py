import copy
import os
import sys
from contextlib import contextmanager

import pandas as pd
import pytest
from fastapi import status

from ..common_fixtures import create_temp_file
from tests.assert_request_worked_as_expected.assert_request_worked_as_expected import assert_request_succeeded_as_expected
from .context_managers import create_temp_excel_files_based_on_all_sheets
from tests.changes_from_default_excels import (
    AllChangesFromDefaultExcels,
    ChangeFromDefaultExcel,
    ExpectedChangesInExcelsAfterUpdateDB,
)
from tests.assert_request_worked_as_expected.db_consistent import assert_db_consistent
from tests.assert_request_worked_as_expected.db_matches_sheet_fixtures import assert_match_sheet_fixtures_db
from tests.assert_request_worked_as_expected.excels_match_sheet_fixtures import assert_match_sheet_fixtures_files
from tests.file_related_fixtures.sheet_fixtures import ExcelSheetBundle, Sheet
from .test_state_class import SimpleChangesTestState
from tests.conftest import ContextForTests

from ..view_name_constants import VIEW1_NAME, VIEW2_NAME, VIEW3_NAME, VIEW4_NAME
from api.models.schemas import UpdateIdsSheet, ChangeIdsResponse

from typing import Callable, Optional, List, Literal, Dict, Union


from dataclasses import dataclass

from handle_ids import convert_what_to_add_to_what_to_change, convert_what_to_remove_to_what_to_change, remove_dups
from view_info import ViewInfo


from .sheet_dataframe_utils import compute_expected_mytb_df, update_table_df


from df_helpers import compare_dataframes_sorted

from collections import namedtuple









#this isnt just the api request body( = payload), the url and method 
# , but also the sheets of files at time of requests
@dataclass
class ApiRequestInput:
    sheets_for_request: List[Sheet]  # sheets used to generate Excel files
    api_method: Literal["post", "put"]     # POST or PUT
    api_url: str                           # endpoint URL
    payload: Optional[list] = None         # request payload (list of dicts)

    @classmethod
    def create_update_ids( #create an api request input from a test context
    # (the sheet fixtures attribue) and id updates ( this is the payload/body of request )
        cls, 
        *, 
        test_context : ContextForTests, 
        api_method: Literal["post", "put"], 
        api_url: str, 
        ids_updates: List[UpdateIdsSheet]
    ):
        return cls(
            sheets_for_request=test_context.all_sheets_fixture,
            api_method=api_method, 
            api_url=api_url,
            payload=[x.model_dump() for x in ids_updates]
        )



@dataclass
class ApiResponseValidation:
    """
    Represents how to validate the API response for a test.

    - expected_error_status_code: if provided → test should expect an error with this status code.
    - expected_success_status_code: expected status code when request succeeds.
    - expected_final_sheets: expected sheets state in DB after request.
    - assert_response_body_fn: optional function to do additional checks on response content.
    """
    expected_error_status_code: Optional[int] = None
    expected_success_status_code: int = status.HTTP_200_OK
    expected_final_sheets: Optional[List[Sheet]] = None
    assert_response_body_fn: Optional[Callable] = None


@dataclass
class UpdateIdsInputsToCalculateResponseValidation:
    """
    Holds all inputs required to compute the expected ApiResponseValidation
    for an update_ids type test.

    Used by run_update_ids_test.
    """
    sheet_updates_for_api: List[UpdateIdsSheet]
    compute_ids_changes_fn: Callable
    should_error_on_duplicates: bool = False
    compute_ids_changes_kwargs: Optional[dict] = None



















# run tests abstractions

def run_api_test(
    test_context: ContextForTests,
    request_input: ApiRequestInput,
    response_validation: ApiResponseValidation
):
    """
    Generalized test runner for any API endpoint that follows this pattern:
    
    - Prepare Excel files → run API request → assert response → assert DB state.
    """
    with create_temp_excel_files_based_on_all_sheets(
        request_input.sheets_for_request, 
        test_context.file_version_dir_tests
    ):
        with mute_stdout():
            if request_input.api_method == "post":
                response = test_context.client.post(request_input.api_url, json=request_input.payload)
            else:
                response = test_context.client.put(request_input.api_url, json=request_input.payload)



        # If error is expected, assert error status code and stop
        if response_validation.expected_error_status_code:
            assert response.status_code == response_validation.expected_error_status_code
            return

        # Assert success status code
        assert response.status_code == response_validation.expected_success_status_code

        # Optional extra checks on response content
        if response_validation.assert_response_body_fn: 
            response_validation.assert_response_body_fn(response)

        # Final check: DB state matches expectations
        assert_request_succeeded_as_expected(
            response,
            response_validation.expected_success_status_code,
            test_context.cursor_with_all_views,
            response_validation.expected_final_sheets,
            test_context.file_version_dir_tests
        )







# --- Helper: determine expected error status code ---
def get_expected_error_status_code_for_ids_request(ids_changes, should_error_on_duplicates):
    # Determine expected error status code if duplicates
    return (
        status.HTTP_422_UNPROCESSABLE_ENTITY
        if (should_error_on_duplicates and does_contain_duplicates(ids_changes)) 
        #only error if should error on dups and contains dups
        else None
    )

# --- Helper: compute expected mytb_df and sheets after request ---
def get_expected_final_sheets_after_ids_request_wrapper(test_context: ContextForTests, ids_changes):
    # Compute expected mytb_df after changes
    expected_mytb_df = compute_expected_mytb_df(test_context.mytb_df, ids_changes)

    # Compute expected sheets after request
    # update the table df - make sure the table contains all the ids it needs before
    return get_expected_sheets_after_change_ids_request(
        update_table_df(test_context.all_sheets_fixture, expected_mytb_df),
        ids_changes
    )


# --- Main test runner for any "update_ids" type API ---
def run_update_ids_test(
    test_context: ContextForTests,
    inputs_to_calc_response_validation: UpdateIdsInputsToCalculateResponseValidation,
    request_input: ApiRequestInput
):
    """
    Generalized test runner for any 'update_ids' type API.

    It computes the expected ApiResponseValidation using the given inputs,
    then runs the API test.
    """

    # --- Step 1: compute expected ids_changes ---
    compute_ids_changes_kwargs = inputs_to_calc_response_validation.compute_ids_changes_kwargs or {}

    # Compute actual ID changes for expected results
    ids_changes = inputs_to_calc_response_validation.compute_ids_changes_fn(
        inputs_to_calc_response_validation.sheet_updates_for_api,
        test_context.cursor_with_all_views,
        **compute_ids_changes_kwargs
    )

    # --- Step 2: determine expected error status code if duplicates ---
    expected_error_status_code = get_expected_error_status_code_for_ids_request(
        ids_changes=ids_changes,
        should_error_on_duplicates=inputs_to_calc_response_validation.should_error_on_duplicates
    )

    # --- Step 3: compute expected mytb_df and sheets after API ---
    expected_all_sheets_after_request = get_expected_final_sheets_after_ids_request_wrapper(
        test_context=test_context,
        ids_changes=ids_changes
    )

    # --- Step 4: build ApiResponseValidation ---
    # Define the assert_response_body_fn. this is an update ids specific function
    # it makes sure the response info matches(info: these are the changes in the ids blah blah)
    # the actual changes in ids passed into body(ids_changes)
    def assert_response_body_fn(response):
        parsed = ChangeIdsResponse(**response.json())
        assert parsed

        response_info = response.json()["updated_ids_info"]
        assert_change_ids_sheet_match_response_info(ids_changes, response_info)

    # the full response validation object. including status codes, the response body itself
    #, the expected sheets(this should be extensively validated - both the files and the db must match the expected sheets)
    response_validation = ApiResponseValidation(
        expected_error_status_code=expected_error_status_code,
        expected_success_status_code=status.HTTP_200_OK,
        expected_final_sheets=expected_all_sheets_after_request,
        assert_response_body_fn=assert_response_body_fn
    )

    # --- Step 5: run the API test ---
    run_api_test(
        test_context=test_context,
        request_input=request_input,
        response_validation=response_validation
    )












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

changes_from_default = [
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
]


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












# check if all keys in subdict are in dict and all values in subdict match dict
def is_subdict(a, b):
    return all(k in b and v == b[k] for k, v in a.items())



# check if any id changes contain duplicates
def does_contain_duplicates(ids_changes : List[UpdateIdsSheet] ):
    for c in ids_changes:
        if len(set(c.ids) ) < len(c.ids): #contains dups
            return True 

    return False

# Create a deep copy of the sheets and apply the id changes. this assumes the table in the 
# UpdateIdsSheet sheets was already updates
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

















#test put /update_db with no changes at all (besides shuffle)
def test_perfect_update_db(test_context: ContextForTests):

    shuffled = copy.deepcopy(test_context.all_sheets_fixture)
    shuffled.total_shuffle()

    response_validation = ApiResponseValidation(
        expected_error_status_code=None,
        expected_success_status_code=status.HTTP_204_NO_CONTENT,
        expected_final_sheets=test_context.all_sheets_fixture,
        assert_response_body_fn=None  # No assertions needed for response body as we expected a 204 no content- no body
    )

    request_input = ApiRequestInput(
        sheets_for_request=shuffled,
        api_method="put",
        api_url="/update_db",
        payload=None
    )

    run_api_test(
        test_context=test_context,
        request_input=request_input,
        response_validation=response_validation
    )








import pytest
from collections import namedtuple
import copy

SheetNameAndFileName = namedtuple("SheetNameAndFileName", ["sheet_name", "file_name"])

# Define the namedtuple for identifying sheets

@pytest.mark.parametrize("sheets_to_copy, sheets_to_remove", [
    # --- Case 1: Remove one sheet, Copy one sheet ---
    (
        [SheetNameAndFileName("view1", "file1")],
        [SheetNameAndFileName("view2", "file1")]
    ),
    # --- Case 2: Copy sheet, then remove the original ---
    (
        [SheetNameAndFileName("view3", "file2")],
        [SheetNameAndFileName("view3", "file2")]
    ),
    # --- Case 3: Copy sheet in file1, and in file2 then remvoe all their originals ---
    (
        [
            SheetNameAndFileName("view1", "file1"), 
            SheetNameAndFileName("view3", "file2")
        ],
        [
            SheetNameAndFileName("view1", "file1"),
            SheetNameAndFileName("view2", "file1"),
            SheetNameAndFileName("view3", "file2"),
        ]
    ),
])
def test_missing_or_too_many_sheets(test_context: ContextForTests, sheets_to_copy, sheets_to_remove):
    # Deepcopy the fixture to avoid modifying the original
    copy_all_sheets_fixture = copy.deepcopy(test_context.all_sheets_fixture)


    # Loop over each (sheet_name, file_name) pair and copy the sheet
    for sheet_to_copy in sheets_to_copy:
        # Deep copy the sheet object so we don't affect the original
        copied_sheet = copy.deepcopy(
            test_context.all_sheets_fixture.get_sheet(sheet_to_copy.file_name, sheet_to_copy.sheet_name)
        )

        # Modify the sheet name to indicate it's a copy
        copied_sheet.view_info.name += "_copy"

        # Add the copied sheet to the 'copy_all_sheets_fixture' under file1
        copy_all_sheets_fixture.add_sheet(sheet_to_copy.file_name, copied_sheet)



    for sheet_to_remove in sheets_to_remove:
        copy_all_sheets_fixture.remove_sheet(sheet_to_remove.file_name, sheet_to_remove.sheet_name)

        if len(copy_all_sheets_fixture.get_sheets_of_file(sheet_to_remove.file_name))  == 0:
            raise Exception("cannot read from excel without sheets! excel is invalid.")

    # print( copy_all_sheets_fixture.str_func_all_sheet_dfs() )

    response_validation = ApiResponseValidation(
        expected_error_status_code=424,
        expected_success_status_code=None,
        expected_final_sheets=None,
        assert_response_body_fn=None
    )

    request_input = ApiRequestInput(
        sheets_for_request=copy_all_sheets_fixture,
        api_method="put",
        api_url="/update_db",
        payload=None
    )

    run_api_test(
        test_context=test_context,
        request_input=request_input,
        response_validation=response_validation
    )






























# test_no_excel_files --> just a put request and make sure we get file mismatch because files are expected in dir before run
def test_no_excel_files(test_context: ContextForTests):
    response = test_context.client.put("/update_db")
    assert response.status_code == status.HTTP_424_FAILED_DEPENDENCY
    assert response.json()["error"] == "FileMismatchError"


# run_error_excel_test_with_different_files --> this function runs tests for errors because the files arent the regular file1 file2 file3 rather corrupt, extra, missing etc.
def run_error_excel_test_with_different_files(
    test_context: ContextForTests,
    setup_func: Callable[[str], None],
    expected_status: int,
    expected_error: str,
):
    with create_temp_excel_files_based_on_all_sheets(
        test_context.all_sheets_fixture,
        test_context.file_version_dir_tests,
    ):
        setup_func(test_context.file_version_dir_tests)

        response = test_context.client.put("/update_db")
        assert response.status_code == expected_status
        assert response.json()["error"] == expected_error


# test_corrupt_excel_files --> writes gibberish to excel file
def test_corrupt_excel_files(test_context: ContextForTests):
    def overwrite_file_with_garbage(dir_path: str):
        file_path = f"{dir_path}/file1.xlsx"
        with open(file_path, "wb") as f:
            f.write(b"This is not a valid Excel file.")

    run_error_excel_test_with_different_files(
        test_context,
        overwrite_file_with_garbage,
        status.HTTP_424_FAILED_DEPENDENCY,
        "InvalidExcelFormatError",
    )


# test_corrupt_excel_files2 --> cuts out most of the excel file
def test_corrupt_excel_files2(test_context: ContextForTests):
    def setup(dir_path: str):
        data = None
        file_path = dir_path + "/file1.xlsx"
        with open(file_path, "rb") as f:
            data = f.read()
        with open(file_path, "wb") as f:
            f.write(data[:50])  # Write only part of the file

    run_error_excel_test_with_different_files(
        test_context,
        setup,
        status.HTTP_424_FAILED_DEPENDENCY,
        "InvalidExcelFormatError",
    )


# test_missing_excel_files --> removes file1
def test_missing_excel_files(test_context: ContextForTests):
    def setup(dir_path: str):
        file_path = dir_path + "/file1.xlsx"
        if os.path.exists(file_path):
            os.remove(file_path)

    run_error_excel_test_with_different_files(
        test_context,
        setup,
        status.HTTP_424_FAILED_DEPENDENCY,
        "FileMismatchError",
    )


# test_additional_excel_files --> copies file1 to new temp file file4(temp = will be deleted after test - context manager)
def test_additional_excel_files(test_context: ContextForTests):
    with create_temp_excel_files_based_on_all_sheets(
        test_context.all_sheets_fixture,
        test_context.file_version_dir_tests
    ):
        file_path1 = test_context.file_version_dir_tests + "/file1.xlsx"
        data = None
        with open(file_path1, "rb") as f:
            data = f.read()

        with create_temp_file("file4", test_context.file_version_dir_tests) as file_path4:
            with open(file_path4, "wb") as f:
                f.write(data)  # Copy file1 to file4

            response = test_context.client.put("/update_db")

            assert response.status_code == status.HTTP_424_FAILED_DEPENDENCY
            assert response.json()["error"] == "FileMismatchError"




































@pytest.mark.parametrize("changes_from_default", changes_from_default )
def test_simple_changes_update_db(test_context: ContextForTests, changes_from_default):
    """
    Test a simple set of changes via /update_db API.

    It builds the test state (expected sheets + input sheets),
    runs /update_db, and asserts the system behaves as expected.
    """
    state = SimpleChangesTestState(test_context.all_sheets_fixture, changes_from_default)

    response_validation = ApiResponseValidation(
        expected_error_status_code=state.expected_error,
        expected_success_status_code=status.HTTP_204_NO_CONTENT,
        expected_final_sheets=state.expected_all_sheets_after_request,
        assert_response_body_fn=None  # No assertions needed for response body as we expected a 204 no content- no body
    )

    request_input = ApiRequestInput(
        sheets_for_request=state.all_sheets_after_implementing_changes,
        api_method="put",
        api_url="/update_db",
        payload=None
    )

    run_api_test(
        test_context=test_context,
        request_input=request_input,
        response_validation=response_validation
    )



# #test changing ids to well... the current ids. and column names to current ids as well.
# # so returns success of course 
# def test_boobs_update_db_success(test_context: ContextForTests):

#     sheets = copy.deepcopy(test_context.all_sheets_fixture)
#     sheets.get_sheet("file1", "view1").change_ids_disregarding_content( [6, 1, 4] ) 
#     sheets.get_sheet("file1", "view1").change_cols_disregarding_content( ["id", "col5","col1", "col2"] )

#     response_validation = ApiResponseValidation(
#         expected_error_status_code=None,
#         expected_success_status_code=status.HTTP_204_NO_CONTENT,
#         expected_final_sheets=test_context.all_sheets_fixture, 
#         assert_response_body_fn=None 
#     )

#     request_input = ApiRequestInput(
#         sheets_for_request=sheets,
#         api_method="put",
#         api_url="/update_db",
#         payload=None
#     )

#     run_api_test(
#         test_context=test_context,
#         request_input=request_input,
#         response_validation=response_validation
#     )



# empty string in end (should be no problem) vs empty string in middle (should fuck everythin up :O )

#empty test missing
#test id not first column + columns dont match
@pytest.mark.parametrize("updated_cols", [
    [],  # no cols :()
    ["supposed", "to", "fuck", "this", "up", "id"],  # id should be first
    ["col5", "col1", "col2", "id"],  # id should be first
    ["id", "wrong col", "another wrong col"],  # wrong column
    ["id", "col5", "col1", "col2", "extra col"],  # extra column
    ["   ", "col5", "col1", "col2"],  # blank column at start
    ["id", "", "col5", "col1", "col2"],  # blank column
    pytest.param(
        ["id", "col5", "col1", "col2", "", "", "   "],
        marks=pytest.mark.xfail(reason="Trailing blank columns"),
    ),
])

def test_modify_sheet_columns_error_in_update_db(test_context: ContextForTests, updated_cols : List[str]):

    sheets = copy.deepcopy(test_context.all_sheets_fixture)

    sheet_to_change = sheets.get_sheet_(VIEW1_NAME)
    old_df = sheet_to_change.sheet_df

    sheet_to_change.change_cols_disregarding_content( updated_cols )
    new_df = sheet_to_change.sheet_df

    if "id" in updated_cols and updated_cols[0] == "id" and compare_dataframes_sorted(old_df,new_df):
        raise Exception("""this test only tests substantial changes. The input has not caused a real change,
         either because of a bug int the test function or because the input passed is exactly what is already in fixtures""") 


    response_validation = ApiResponseValidation(
        expected_error_status_code=status.HTTP_424_FAILED_DEPENDENCY,
        expected_success_status_code = None,
        expected_final_sheets=None, ########## NO NEED HERE - WE ARE TESTING PURELY ERRORS 
        assert_response_body_fn=None  
    )

    request_input = ApiRequestInput(
        sheets_for_request=sheets,
        api_method="put",
        api_url="/update_db",
        payload=None
    )

    run_api_test(
        test_context=test_context,
        request_input=request_input,
        response_validation=response_validation
    )


@pytest.mark.parametrize("updated_ids", [
    [],  # no ids
    [6, 1, 4, 100],  # non-existing id in table
    [6, 1, 4, 2],  # non-existing id in sheet
    [6],  # missing ids
    ["", 6, 1, 4], #  empty row start
    ["  ", 6, 1, 4], #empty row(whitspaces) - start
    [6, "", 1, 4], #  empty row middle
    [6, 1, "  ", 4], #empty row(whitspaces) - middle
    [6, 1, 4, "string"], #invalid id - string 

    pytest.param( # this is a legal input as ids --> just means trailing empty row
        [6, 1, 4, ""],  
        marks=pytest.mark.xfail(reason="Trailing blank/invalid ids"),
    ),
    pytest.param(
        [6, 1, 4, "", "", "    "], # this is a legal input as ids --> just means trailing empty(including whitespaces actually) rows
        marks=pytest.mark.xfail(reason="Trailing blank/invalid ids"),
    ),
])
def test_modify_sheet_ids_error_in_update_db(test_context: ContextForTests, updated_ids : List[int] ):

    sheets = copy.deepcopy(test_context.all_sheets_fixture)

    sheet_to_change = sheets.get_sheet_(VIEW1_NAME)
    old_df = sheet_to_change.sheet_df

    sheet_to_change.change_ids_disregarding_content( updated_ids )
    new_df = sheet_to_change.sheet_df

    response_validation = ApiResponseValidation(
        expected_error_status_code=status.HTTP_424_FAILED_DEPENDENCY,
        expected_success_status_code = None,
        expected_final_sheets=None, ########## NO NEED HERE - WE ARE TESTING PURELY ERRORS 
        assert_response_body_fn=None  
    )

    request_input = ApiRequestInput(
        sheets_for_request=sheets,
        api_method="put",
        api_url="/update_db",
        payload=None
    )

    run_api_test(
        test_context=test_context,
        request_input=request_input,
        response_validation=response_validation
    )






































# Helper to create validation input object for run_update_ids_test
def make_inputs_to_calc_response_validation(
    sheet_updates,
    compute_fn,
    should_error_on_duplicates=False,
    compute_kwargs=None
):
    return UpdateIdsInputsToCalculateResponseValidation(
        sheet_updates_for_api=sheet_updates,
        compute_ids_changes_fn=compute_fn,
        should_error_on_duplicates=should_error_on_duplicates,
        compute_ids_changes_kwargs=compute_kwargs
    )


# --- Test: change_ids
# Sends PUT request to /change_ids
# Verifies response matches expected changes (with duplicates error check)
@pytest.mark.parametrize("ids_changes", change_ids_test_cases)
def test_change_ids(test_context: ContextForTests, ids_changes):
    request_input = ApiRequestInput.create_update_ids(
        test_context=test_context,
        api_method="put",
        api_url="/change_ids",
        ids_updates=ids_changes
    )

    run_update_ids_test(
        test_context=test_context,
        inputs_to_calc_response_validation=make_inputs_to_calc_response_validation(
            ids_changes,
            compute_fn=lambda x, cursor: x,
            should_error_on_duplicates=True
        ),
        request_input=request_input
    )


# --- Test: add_ids
# Sends POST request to /add_ids
# Verifies response adds IDs correctly (with duplicates error check)
@pytest.mark.parametrize("ids_additions", add_ids_test_cases)
def test_add_ids(test_context: ContextForTests, ids_additions):
    request_input = ApiRequestInput.create_update_ids(
        test_context=test_context,
        api_method="post",
        api_url="/add_ids",
        ids_updates=ids_additions
    )

    run_update_ids_test(
        test_context=test_context,
        inputs_to_calc_response_validation=make_inputs_to_calc_response_validation(
            ids_additions,
            compute_fn=convert_what_to_add_to_what_to_change,
            should_error_on_duplicates=True
        ),
        request_input=request_input
    )


# --- Test: change_ids_allow_dups_in_input
# Sends PUT request to /change_ids_allow_dups_in_input
# Verifies response allows duplicates and handles them by removing
@pytest.mark.parametrize("ids_changes_allow_dups", change_ids_test_cases)
def test_change_ids_allow_dups_in_input(test_context: ContextForTests, ids_changes_allow_dups):
    request_input = ApiRequestInput.create_update_ids(
        test_context=test_context,
        api_method="put",
        api_url="/change_ids_allow_dups_in_input",
        ids_updates=ids_changes_allow_dups
    )

    run_update_ids_test(
        test_context=test_context,
        inputs_to_calc_response_validation=make_inputs_to_calc_response_validation(
            ids_changes_allow_dups,
            compute_fn=lambda x, cursor: remove_dups(x)
        ),
        request_input=request_input
    )


# --- Test: add_ids_allow_dups_in_input
# Sends PUT request to /add_ids_allow_dups_in_input
# Verifies response allows duplicates and removes them using kwargs
@pytest.mark.parametrize("ids_additions_allow_dups", add_ids_test_cases)
def test_add_ids_allow_dups_in_input(test_context: ContextForTests, ids_additions_allow_dups):
    request_input = ApiRequestInput.create_update_ids(
        test_context=test_context,
        api_method="put",
        api_url="/add_ids_allow_dups_in_input",
        ids_updates=ids_additions_allow_dups
    )

    run_update_ids_test(
        test_context=test_context,
        inputs_to_calc_response_validation=make_inputs_to_calc_response_validation(
            ids_additions_allow_dups,
            compute_fn=convert_what_to_add_to_what_to_change,
            compute_kwargs={"remove_duplicates": True}
        ),
        request_input=request_input
    )


# --- Test: remove_ids
# Sends PUT request to /remove_ids
# Verifies response correctly removes specified IDs
@pytest.mark.parametrize("ids_getting_removed", remove_ids_test_cases)
def test_remove_ids(test_context: ContextForTests, ids_getting_removed):
    request_input = ApiRequestInput.create_update_ids(
        test_context=test_context,
        api_method="put",
        api_url="/remove_ids",
        ids_updates=ids_getting_removed
    )

    run_update_ids_test(
        test_context=test_context,
        inputs_to_calc_response_validation=make_inputs_to_calc_response_validation(
            ids_getting_removed,
            compute_fn=convert_what_to_remove_to_what_to_change
        ),
        request_input=request_input
    )











































