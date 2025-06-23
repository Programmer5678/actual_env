import pandas as pd
from typing import List, Set

from tests.test_update_db.test_update_db import ExcelSheetBundle, Sheet
from api.models.schemas import UpdateIdsSheet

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

def get_new_ids_to_add(mytb_df: pd.DataFrame, all_ids_in_change: Set[int]) -> Set[int]:
    """
    Determine which IDs from the changes are not yet present in the existing DataFrame.

    Args:
        mytb_df: Original DataFrame containing existing rows with an "id" column.
        all_ids_in_change: Set of IDs from the change requests.

    Returns:
        A set of IDs that are in all_ids_in_change but missing from mytb_df.
    """
    existing = set(mytb_df["id"])
    return all_ids_in_change - existing

def build_rows_with_only_ids_filled(new_ids: Set[int], column_names: List[str]) -> pd.DataFrame:
    """
    Construct a DataFrame with one empty row per new ID, filling only the "id" column.

    Args:
        new_ids: Set of new IDs to add as rows.
        column_names: Iterable of column names for the DataFrame.

    Returns:
        A DataFrame containing rows with only the "id" set, other columns as ''.
    """
    template = {col: "" for col in column_names}
    rows = []
    for id_ in new_ids:
        row = template.copy()
        row["id"] = id_
        rows.append(row)
    return pd.DataFrame(rows)

def compute_expected_mytb_df(mytb_df: pd.DataFrame, ids_changes: List[UpdateIdsSheet]) -> pd.DataFrame:
    """
    Return the expected DataFrame after applying changes.

    This function:
    - Extracts all unique IDs from the changes.
    - Finds which of these IDs are not already in the existing DataFrame.
    - Creates empty rows for those new IDs (only "id" populated).
    - Concatenates the new rows to the original DataFrame and returns the result.

    Args:
        mytb_df: The original DataFrame representing the current state.
        ids_changes: List of UpdateIdsSheet instances describing requested ID changes.

    Returns:
        A new DataFrame including all original rows plus rows for new IDs added.
    """
    all_ids = get_all_ids_in_change(ids_changes)
    new_ids = get_new_ids_to_add(mytb_df, all_ids)
    new_rows = build_rows_with_only_ids_filled(new_ids, list(mytb_df.columns))
    return pd.concat([mytb_df, new_rows], ignore_index=True)

def update_table_df(all_sheets: ExcelSheetBundle, expected_mytb_df: pd.DataFrame) -> ExcelSheetBundle:
    """
    Return a new ExcelSheetBundle where each Sheet has its table_df replaced with expected_mytb_df.

    Args:
        all_sheets: The original ExcelSheetBundle containing the Sheets.
        expected_mytb_df: The new DataFrame to assign as table_df to each Sheet.

    Returns:
        A new ExcelSheetBundle with updated Sheets.
    """
    return ExcelSheetBundle([Sheet(s.view_info, expected_mytb_df) for s in all_sheets.get_all_sheets()])
