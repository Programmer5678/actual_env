from typing import List, Dict, Any
from tests.test_update_db.test_update_db import ContextForTests, Response, Sheet

def assert_request_succeeded_as_expected(
    response: Response,
    expected_status: int,
    cursor: Any,
    expected_sheets: List[Sheet],
    file_version_dir: str
) -> None:
    # Final check: database state matches expectations
    # (Your original implementation here)
    pass

def assert_change_ids_sheet_match_response_info(
    ids_changes: List[Any],
    response_info: List[Dict[str, Any]]
) -> None:
    # Lengths must match (1 response per input sheet)
    # For each input, check that view_name + ids match
    pass

def does_contain_duplicates(ids_changes: List[Any]) -> bool:
    # Return True if any UpdateIdsSheet has duplicate IDs
    for c in ids_changes:
        if len(set(c.ids)) < len(c.ids):
            return True
    return False

def is_subdict(a: Dict[Any, Any], b: Dict[Any, Any]) -> bool:
    # Check if dict a is contained within dict b (key/value pairs)
    return all(k in b and b[k] == v for k, v in a.items())
