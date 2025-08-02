import copy
from typing import List, Dict

from fastapi import status

from tests.fixtures.file_related_fixtures.sheet_classes import ExcelSheetBundle
from tests.conftest import ContextForTests
from api.models.schemas import UpdateIdsSheet, ChangeIdsResponse
from tests.run_api_tests.run_api_tests_related_classes import (
    ApiRequestInput,
    ApiResponseValidation,
    UpdateIdsInputsToCalculateResponseValidation,
)
from .update_ids_test_df_utils import compute_expected_mytb_df, replace_table_df_in_all_sheets
from tests.run_api_tests.run_api_tests import run_api_test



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

    # check if all keys in subdict are in dict and all values in subdict match dict
    def is_subdict(a, b):
        return all(k in b and v == b[k] for k, v in a.items())

    # Lengths must match (1 response per input)
    assert len(response_info) == len(ids_changes)

    # For each item: check that all keys/values in the input also appear in the response_info
    for i in range(len(response_info)):
        # Convert input object to dict, and check that it's a subdict of the response
        assert is_subdict(ids_changes[i].model_dump(), response_info[i])


# --- Helper: determine expected error status code ---
def get_expected_error_status_code_for_ids_request(ids_changes, should_error_on_duplicates):
    # Determine expected error status code if duplicates
    return (
        status.HTTP_422_UNPROCESSABLE_ENTITY
        if (should_error_on_duplicates and UpdateIdsSheet.does_contain_duplicates(ids_changes)) 
        #only error if should error on dups and contains dups
        else None
    )

# --- Helper: compute expected mytb_df and sheets after request ---
def get_expected_final_sheets_after_ids_request_wrapper(context_for_tests_local: ContextForTests, ids_changes):
    # Compute expected mytb_df after changes
    expected_mytb_df = compute_expected_mytb_df(context_for_tests_local.mytb_df, ids_changes)

    # Compute expected sheets after request
    # update the table df - make sure the table contains all the ids it needs before
    return get_expected_sheets_after_change_ids_request(
        replace_table_df_in_all_sheets(context_for_tests_local.all_sheets_fixture, expected_mytb_df),
        ids_changes
    )


# --- Main test runner for any "update_ids" type API ---
def run_update_ids_test(
    context_for_tests_local: ContextForTests,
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
        context_for_tests_local.cursor_with_all_views,
        **compute_ids_changes_kwargs
    )

    # --- Step 2: determine expected error status code if duplicates ---
    expected_error_status_code = get_expected_error_status_code_for_ids_request(
        ids_changes=ids_changes,
        should_error_on_duplicates=inputs_to_calc_response_validation.should_error_on_duplicates
    )

    # --- Step 3: compute expected mytb_df and sheets after API ---
    expected_all_sheets_after_request = get_expected_final_sheets_after_ids_request_wrapper(
        context_for_tests_local=context_for_tests_local,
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
        context_for_tests_local=context_for_tests_local,
        request_input=request_input,
        response_validation=response_validation
    )
