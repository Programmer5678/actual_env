
from tests.changes_in_cell_content_excels import CellContentChangesUpdateDBTestState
from tests.run_api_tests.run_api_tests import run_api_test
from tests.run_api_tests.run_api_tests_related_classes import ApiRequestInput, ApiResponseValidation
from tests.test_cases.parametrize_test_cases_update_db import changes_in_cell_content
from tests.conftest import ContextForTests
from fastapi import status
import pytest




@pytest.mark.parametrize("changes_in_cell_content", changes_in_cell_content )
def test_cell_content_changes_update_db(context_for_tests_share_with_sync: ContextForTests, changes_in_cell_content):
    """
    Test a simple set of changes via /update_db API.

    It builds the test state (expected sheets + input sheets),
    runs /update_db, and asserts the system behaves as expected.
    """
    state = CellContentChangesUpdateDBTestState(context_for_tests_share_with_sync.all_sheets_fixture, changes_in_cell_content)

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

    context_for_tests_share_with_sync.cursor_with_all_views.execute("select file_name, link from file_sync")
    file_sync_pairings = list(context_for_tests_share_with_sync.cursor_with_all_views.fetchall())


    run_api_test(
        context_for_tests_local=context_for_tests_share_with_sync,
        request_input=request_input,
        response_validation=response_validation
    )

