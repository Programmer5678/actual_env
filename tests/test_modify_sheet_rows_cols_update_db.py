import copy
from typing import List
import pytest

from backend.df.df_helpers import compare_dataframes_sorted
from tests.run_api_tests.run_api_tests import run_api_test
from tests.run_api_tests.run_api_tests_related_classes import ApiRequestInput, ApiResponseValidation
from tests.view_name_constants import VIEW1_NAME

from fastapi import status

from .test_cases.parametrize_test_cases_update_db import modify_sheet_cols_test_cases, modify_sheets_ids_test_cases
from tests.conftest import ContextForTests


@pytest.mark.parametrize("updated_cols", modify_sheet_cols_test_cases)
def test_modify_sheet_columns_error_in_update_db(context_for_tests_local: ContextForTests, updated_cols : List[str]):

    sheets = copy.deepcopy(context_for_tests_local.all_sheets_fixture)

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
        context_for_tests_local=context_for_tests_local,
        request_input=request_input,
        response_validation=response_validation
    )


@pytest.mark.parametrize("updated_ids", modify_sheets_ids_test_cases)
def test_modify_sheet_ids_error_in_update_db(context_for_tests_local: ContextForTests, updated_ids : List[int] ):

    sheets = copy.deepcopy(context_for_tests_local.all_sheets_fixture)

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
        context_for_tests_local=context_for_tests_local,
        request_input=request_input,
        response_validation=response_validation
    )

