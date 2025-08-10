import pandas as pd
from typing import List, Set

from tests.fixtures.file_related_fixtures.sheet_classes import ExcelSheetBundle, Sheet
from api.models.schemas import UpdateIdsSheet

from backend.df.df_helpers import add_empty_rows_for_new_ids


def get_all_ids_in_change(ids_changes: List[UpdateIdsSheet]) -> Set[int]:
    """
    Extract all unique IDs present in the list of UpdateIdsSheet objects.

    Args:
        ids_changes: List of UpdateIdsSheet instances containing ids and view_names.

    Returns:
        A set of all unique ids found in ids_changes.
    """
    all_ids = set()
    for change in ids_changes:
        all_ids.update(change.ids)
    return all_ids


def compute_expected_mytb_df(mytb_df: pd.DataFrame, ids_changes: List[UpdateIdsSheet]) -> pd.DataFrame:
    """
    Return the expected DataFrame after applying UpdateIdsSheet changes.

    This function:
    - Extracts all unique IDs from the changes.
    - Adds rows with new IDs that are not already in the DataFrame.

    Args:
        mytb_df: The original DataFrame representing the current state.
        ids_changes: List of UpdateIdsSheet instances describing requested ID changes.

    Returns:
        A new DataFrame including all original rows plus rows for new IDs added.
    """
    all_ids = get_all_ids_in_change(ids_changes)
    return add_empty_rows_for_new_ids(mytb_df, list(all_ids))




def replace_table_df_in_all_sheets(all_sheets: ExcelSheetBundle, expected_mytb_df: pd.DataFrame) -> ExcelSheetBundle:
    """
    Return a new ExcelSheetBundle where each Sheet has its table_df replaced with expected_mytb_df.
    --> meaning the Sheet object now represents a different sheet(sheet = table + filters in view info = ids and cols)

    Args:
        all_sheets: The original ExcelSheetBundle containing the Sheets.
        expected_mytb_df: The new DataFrame to assign as table_df to each Sheet.

    Returns:
        A new ExcelSheetBundle with updated Sheets.
    """
    return ExcelSheetBundle([Sheet(s.view_info, expected_mytb_df) for s in all_sheets.get_all_sheets()])
