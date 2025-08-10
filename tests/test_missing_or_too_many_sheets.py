# Define the namedtuple for identifying sheets
import copy
import pytest

from tests.conftest import ContextForTests
from tests.run_api_tests.run_api_tests import run_api_test
from tests.run_api_tests.run_api_tests_related_classes import ApiRequestInput, ApiResponseValidation
from .test_cases.parametrize_test_cases_update_db import update_and_remove_sheets_test_cases


@pytest.mark.parametrize("sheets_to_copy, sheets_to_remove", update_and_remove_sheets_test_cases)
def test_missing_or_too_many_sheets(context_for_tests_local: ContextForTests, sheets_to_copy, sheets_to_remove):
    # Deepcopy the fixture to avoid modifying the original
    copy_all_sheets_fixture = copy.deepcopy(context_for_tests_local.all_sheets_fixture)


    # Loop over each (sheet_name, file_name) pair and copy the sheet
    for sheet_to_copy in sheets_to_copy:
        # Deep copy the sheet object so we don't affect the original
        copied_sheet = copy.deepcopy(
            context_for_tests_local.all_sheets_fixture.get_sheet(sheet_to_copy.file_name, sheet_to_copy.sheet_name)
        )

        # Modify the sheet name to indicate it's a copy
        copied_sheet.set_name_decoded( copied_sheet.get_name_decoded() +  "_copy" )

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
        context_for_tests_local=context_for_tests_local,
        request_input=request_input,
        response_validation=response_validation
    )


