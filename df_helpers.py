import pandas as pd
from typing import List, Set





def get_new_cols_to_add(df : pd.DataFrame,  updated_cols_set: Set[str]) -> Set[str] :
    existing = set(df.columns)
    return updated_cols_set - existing

def add_empty_cols_for_new_cols( df : pd.DataFrame, updated_cols_set: Set[str] ):


    nonexisting_cols = get_new_cols_to_add( df, updated_cols_set )

    res = df.copy()

    for c in nonexisting_cols: # create the new empty columns
        res[ c ] = ''
    
    return res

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



def filter_df_ids(df : pd.DataFrame, ids : Set[int] ) -> pd.DataFrame:
    return df[ df['id'].isin(ids) ]


def get_new_ids_to_add(df: pd.DataFrame, updated_ids_set: Set[int]) -> Set[int]:
    """
    Determine which IDs from the changes are not yet present in the existing DataFrame.

    Args:
        df: Original DataFrame containing existing rows with an "id" column.
        updated_ids_set: Set of new IDs to add

    Returns:
        A set of IDs that are in updated_ids_set but missing from df.
    """
    existing = set(df["id"])
    return updated_ids_set - existing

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