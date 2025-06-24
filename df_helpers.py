import pandas as pd
from typing import List, Set

#compares the df's substantially
#we dont care about index, dont care about order of rows, order of columns!
def compare_dataframes_sorted(df1, df2):

    df1_sorted_cols = df1[sorted(df1.columns)]
    df2_sorted_cols = df2[sorted(df2.columns)]
    
    df1_sorted = df1_sorted_cols.sort_values(by='id').reset_index(drop=True)
    df2_sorted = df2_sorted_cols.sort_values(by='id').reset_index(drop=True)

    return df1_sorted.equals(df2_sorted.reset_index(drop=True))

def get_new_cols_to_add(df : pd.DataFrame,  updated_cols_set: List[str]) -> List[str] :
    existing = set(df.columns)
    set_of_new_cols = set(updated_cols_set) - existing
    return [ x for x in updated_cols_set if x in set_of_new_cols]


# work to maintain order of columns in df(still new columns at the end)
def add_empty_cols_for_new_cols( df : pd.DataFrame, updated_cols_set: List[str] ):

    old_cols = df.columns
    new_cols = get_new_cols_to_add( df, updated_cols_set )
    all_cols = list(old_cols) + list(new_cols)

    res = df.copy()

    for c in new_cols: # create the new empty columns
        res[ c ] = ''
    
    res = res[ all_cols ] # maintain order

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


def get_new_ids_to_add(df: pd.DataFrame, updated_ids_list: List[int]) -> List[int]:
    """
    Determine which IDs from the changes are not yet present in the existing DataFrame.

    Args:
        df: Original DataFrame containing existing rows with an "id" column.
        updated_ids_set: List of new IDs to add

    Returns:
        A list of IDs that are in updated_ids_set but missing from df.
    """
    existing = set(df["id"])
    set_of_new_ids = set(updated_ids_list) - existing
    return [ x for x in updated_ids_list if x in set_of_new_ids]

def build_rows_with_only_ids_filled(new_ids: List[int], column_names: List[str]) -> pd.DataFrame:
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





def add_empty_rows_for_new_ids(df: pd.DataFrame, updated_ids: List[int]) -> pd.DataFrame:
    """
    Append new rows with only 'id' populated for any IDs not already in the DataFrame.

    Args:
        df: Original DataFrame.
        updated_ids: List of IDs to ensure are in the DataFrame.

    Returns:
        DataFrame with original and newly added empty rows (where needed).
    """

    # Example run:
    # df ids =  1 2 3 4 5
    # updated_ids = 2 4 6 7
    # --> new_ids = 6 7 (ids that are totally new - need new empty row appended)
    # old_ids = 1 3 5 (ids that were in the df ids but arent in the updated ids. those will still be in the table)
    # all_ids = 1 3 5 2 4 6 7 (the values are updated_ids union df ids. but the order? 
    #all the updated ids in the end and original order of updated_ids preserved)

    new_ids = get_new_ids_to_add(df, updated_ids) #ids that are in updated_ids but not df ids
    
    old_ids =  [id for id in list(df["id"]) if id not in updated_ids ] #ids not in updated_ids
    all_ids =  old_ids + updated_ids #these are the ids, the old_ids(ids that are not in updated_ids) first 
    #then the updated_ids in the original order

    new_rows = build_rows_with_only_ids_filled(new_ids, list(df.columns))

    df_with_new_rows_appended = pd.concat([df, new_rows], ignore_index=True)

    return df_with_new_rows_appended.set_index('id').loc[all_ids].reset_index() # preserve order of updated_ids




# need to define a new function - reverse rows in df + reverse cols in df


# def df_reverse_row_order(df : pd.DataFrame):
#     return df.iloc[::-1] 

# def df_reverse_col_order(df: pd.DataFrame):
#     return df[df.columns[::-1]]