import pandas as pd
from typing import List, Set


def filter_df_ids(df : pd.DataFrame, ids : Set[int] ) -> pd.DataFrame:
    return df[ df['id'].isin(ids) ]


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



def add_empty_rows_for_new_ids(df: pd.DataFrame, all_ids: Set[int]) -> pd.DataFrame:
    """
    Append new rows with only 'id' populated for any IDs not already in the DataFrame.

    Args:
        df: Original DataFrame.
        all_ids: List of IDs to ensure are in the DataFrame.

    Returns:
        DataFrame with original and newly added empty rows (where needed).
    """
    new_ids = get_new_ids_to_add(df, all_ids)
    new_rows = build_rows_with_only_ids_filled(new_ids, list(df.columns))
    return pd.concat([df, new_rows], ignore_index=True)