import os, sys
from contextlib import contextmanager

from tests.test_update_db.models import (
    ApiRequestInput,
    ApiResponseValidation,
    UpdateIdsInputsToCalculateResponseValidation
)
from tests.test_update_db.assertions import (
    assert_request_succeeded_as_expected,
    does_contain_duplicates,
    assert_change_ids_sheet_match_response_info
)
from tests.test_update_db.dataframe_utils import (
    compute_expected_mytb_df,
    update_table_df
)
from tests.test_update_db.test_update_db import ChangeIdsResponse

@contextmanager
def mute_stdout():
    saved_stdout = sys.stdout
    sys.stdout = open(os.devnull, "w")
    try:
        yield
    finally:
        sys.stdout.close()
        sys.stdout = saved_stdout

def run_api_test(
    test_context,
    request_input: ApiRequestInput,
    response_validation: ApiResponseValidation
) -> None:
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
                response = test_context.client.post(
                    request_input.api_url, json=request_input.payload
                )
            else:
                response = test_context.client.put(
                    request_input.api_url, json=request_input.payload
                )

        # If error is expected, assert error status code and stop
        if response_validation.expected_error_status_code is not None:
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

def run_update_ids_test(
    test_context,
    inputs_to_calc_response_validation: UpdateIdsInputsToCalculateResponseValidation,
    request_input: ApiRequestInput
) -> None:
    """
    Generalized test runner for any 'update_ids' type API.

    It computes the expected ApiResponseValidation using the given inputs,
    then runs the API test.
    """
    compute_ids_changes_kwargs = inputs_to_calc_response_validation.compute_ids_changes_kwargs or {}

    # Compute actual ID changes for expected results
    ids_changes = inputs_to_calc_response_validation.compute_ids_changes_fn(
        inputs_to_calc_response_validation.sheet_updates_for_api,
        test_context.cursor_with_all_views,
        **compute_ids_changes_kwargs
    )

    # Determine expected error status code if duplicates
    expected_error_status_code = (
        status.HTTP_422_UNPROCESSABLE_ENTITY
        if (inputs_to_calc_response_validation.should_error_on_duplicates and does_contain_duplicates(ids_changes))
        else None
    )

    # Compute expected mytb_df after changes
    expected_mytb_df = compute_expected_mytb_df(test_context.mytb_df, ids_changes)

    # Compute expected sheets after request
    expected_all_sheets_after_request = update_table_df(
        test_context.all_sheets_fixture, expected_mytb_df
    )

    # Define the assert_response_body_fn
    def assert_response_body_fn(response):
        parsed = ChangeIdsResponse(**response.json())
        assert parsed

        response_info = response.json()["updated_ids_info"]
        assert_change_ids_sheet_match_response_info(ids_changes, response_info)

    # Build ApiResponseValidation
    response_validation = ApiResponseValidation(
        expected_error_status_code=expected_error_status_code,
        expected_success_status_code=status.HTTP_200_OK,
        expected_final_sheets=expected_all_sheets_after_request,
        assert_response_body_fn=assert_response_body_fn
    )

    # Run the API test
    run_api_test(test_context, request_input, response_validation)
