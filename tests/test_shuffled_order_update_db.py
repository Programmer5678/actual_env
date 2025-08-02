#test put /update_db with no changes at all (besides shuffle - shuffle everything - file order - sheet order - row order - col order)
import copy
from tests.conftest import ContextForTests
from tests.run_api_tests.run_api_tests import run_api_test
from tests.run_api_tests.run_api_tests_related_classes import ApiRequestInput, ApiResponseValidation
from fastapi import status

def test_shuffled_order_update_db(context_for_tests_local: ContextForTests):

    shuffled = copy.deepcopy(context_for_tests_local.all_sheets_fixture)
    shuffled.total_shuffle()

    response_validation = ApiResponseValidation(
        expected_error_status_code=None,
        expected_success_status_code=status.HTTP_204_NO_CONTENT,
        expected_final_sheets=context_for_tests_local.all_sheets_fixture,
        assert_response_body_fn=None  # No assertions needed for response body as we expected a 204 no content- no body
    )

    request_input = ApiRequestInput(
        sheets_for_request=shuffled,
        api_method="put",
        api_url="/update_db_core",
        payload=None
    )

    run_api_test(
        context_for_tests_local=context_for_tests_local,
        request_input=request_input,
        response_validation=response_validation
    )
