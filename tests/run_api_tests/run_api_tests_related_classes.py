from dataclasses import dataclass
from typing import Callable, Optional, List, Literal

from fastapi import status

from api.models.schemas import UpdateIdsSheet
from tests.conftest import ContextForTests
from tests.fixtures.file_related_fixtures.sheet_classes import Sheet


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
        context_for_tests_local : ContextForTests, 
        api_method: Literal["post", "put"], 
        api_url: str, 
        ids_updates: List[UpdateIdsSheet]
    ):
        return cls(
            sheets_for_request=context_for_tests_local.all_sheets_fixture,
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