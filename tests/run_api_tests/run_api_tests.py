import pytest
from fastapi import status



from backend.files.legal_excel import does_dir_contain_files_as_expected
from tests.assert_request_worked_as_expected.assert_request_worked_as_expected import assert_request_succeeded_as_expected
from ..create_temp_files_context_managers import create_temp_excel_files_based_on_all_sheets
from tests.conftest import ContextForTests
from .run_api_tests_related_classes import ApiRequestInput, ApiResponseValidation

from contextlib import contextmanager



# @contextmanager
# def mute_stdout():

#     import sys
#     import os

#     saved_stdout = sys.stdout
#     sys.stdout = open(os.devnull, 'w')
#     try:
#         yield
#     finally:
#         sys.stdout.close()
#         sys.stdout = saved_stdout


# run tests abstractions

def run_api_test(
    context_for_tests_local: ContextForTests,
    request_input: ApiRequestInput,
    response_validation: ApiResponseValidation
):
    """
    Generalized test runner for any API endpoint that follows this pattern:
    
    - Prepare Excel files → run API request → assert response → assert DB state.
    """
    with create_temp_excel_files_based_on_all_sheets(
        request_input.sheets_for_request, 
        context_for_tests_local.file_version_dir_tests,
        context_for_tests_local.mytb_df
    ):
        
        if request_input.api_method == "post":
            response = context_for_tests_local.client.post(request_input.api_url, json=request_input.payload)
        
        else:
            print(request_input.api_url, request_input.payload)
            response = context_for_tests_local.client.put(request_input.api_url, json=request_input.payload)

        # If error is expected, assert error status code and stop
        if response_validation.expected_error_status_code:
            print("response codes compare: ",response.status_code, response_validation.expected_error_status_code  )
            assert response.status_code == response_validation.expected_error_status_code
            return

        print("response codes compare: ",response.status_code, response_validation.expected_success_status_code  )        
        # Assert success status code
        assert response.status_code == response_validation.expected_success_status_code

        # Optional extra checks on response content
        if response_validation.assert_response_body_fn: 
            response_validation.assert_response_body_fn(response)

        # Final check: DB state matches expectations
        assert_request_succeeded_as_expected(
            context_for_tests_local,
            response,
            response_validation
        )
