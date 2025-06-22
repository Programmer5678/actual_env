from dataclasses import dataclass
from typing import List, Optional, Callable, Literal

from api.models.schemas import UpdateIdsSheet
from tests.file_related_fixtures.sheet_fixture import Sheet
from starlette.testclient import Response  # for type-hinting response objects

@dataclass
class ApiRequestInput:
    excel_sheets_for_context: List[Sheet]  # sheets used to generate Excel files
    api_method: Literal["post", "put"]     # POST or PUT
    api_url: str                           # endpoint URL
    payload: Optional[list[dict]] = None   # request payload (dict or list of dicts)

@dataclass
class ApiResponseValidation:
    """
    Represents how to validate the API response for a test.

    - expected_error_status_code: if provided → test expects an error with this status code.
    - expected_success_status_code: expected status code when request succeeds.
    - expected_final_sheets: expected sheets state in DB after request.
    - assert_response_fn: optional function to do extra assertions on response content.
    """
    expected_error_status_code: Optional[int]
    expected_success_status_code: int
    expected_final_sheets: Optional[List[Sheet]]
    assert_response_fn: Optional[Callable[[Response], None]] = None

@dataclass
class UpdateIdsInputsToCalculateResponseValidation:
    """
    Holds all inputs required to compute the expected ApiResponseValidation
    for an update_ids type test.

    Used by run_update_ids_test.
    """
    sheet_updates_for_api: List[UpdateIdsSheet]
    compute_ids_changes_fn: Callable[[List[UpdateIdsSheet], Any], List[Any]]
    should_error_on_duplicates: bool = False
    compute_ids_changes_kwargs: Optional[dict] = None
