from typing import List, Set, Tuple
import pandas as pd
import psycopg
from api.dependencies import Dependencies
from backend.df.df_helpers import compare_dataframes_sorted
from backend.domain_errors import SchemaAlreadyCreatedError, SchemaDoesNotExistError
from backend.files.dump_views_to_excel import dump_views, dump_views_and_table, get_view_from_db
from backend.view_helpers import get_all_views_from_views_table
from backend.view_info import ViewInfo
from copy_schema import copy_schema, drop_schema, exists_schema, new_schema, run_query, set_search_path_to_schema

import pickle

from sql_safe_strings.sql_safe_strings_db_queries import execute_with_encoding
from tests.assert_request_worked_as_expected.db_consistent import assert_db_consistent
from tests.fixtures.file_related_fixtures.sheet_classes import extract_view_df_from_table_df








class ViewComparison:
    """
    Compares two lists of (ViewInfo, DataFrame) pairs: an old list and a new list.
    
    Determines which views were:
    - created (only in new)
    - deleted (only in old)
    - unchanged (same name, identical ViewInfo and DataFrame)
    - modified (same name, but ViewInfo or DataFrame changed)
    """
    def __init__(
        self,
        old: List[Tuple[ViewInfo, pd.DataFrame]],
        new: List[Tuple[ViewInfo, pd.DataFrame]],
    ):
        self.old_dict = {vi.name: (vi, df) for vi, df in old}
        self.new_dict = {vi.name: (vi, df) for vi, df in new}

        old_names = set(self.old_dict)
        new_names = set(self.new_dict)

        self.created: Set[str] = new_names - old_names
        self.deleted: Set[str] = old_names - new_names
        self.same: Set[str] = set()
        self.modified: Set[str] = set()

        common_names = old_names & new_names
        for name in common_names:
            old_vi, old_df = self.old_dict[name]
            new_vi, new_df = self.new_dict[name]

            if (
                old_vi.__dict__ == new_vi.__dict__ #metadata
                and compare_dataframes_sorted(old_df, new_df) #content
            ):
                self.same.add(name)
            else:
                self.modified.add(name)

    @staticmethod
    def test_manual_dfs():
        """Manual test: compares old/new views with different change types."""
        # OLD SETUP
        vi_old_1 = ViewInfo.create("view1", ["id", "a"], [1, 2])
        vi_old_2 = ViewInfo.create("view2", ["id", "b"], [10])
        vi_old_3 = ViewInfo.create("view3", ["id", "c"], [5, 6])

        df_old_1 = pd.DataFrame({"id": [1, 2], "a": ["x", "y"]})
        df_old_2 = pd.DataFrame({"id": [10], "b": ["val"]})
        df_old_3 = pd.DataFrame({"id": [5, 6], "c": ["m", "n"]})

        old = [
            (vi_old_1, df_old_1),
            (vi_old_2, df_old_2),
            (vi_old_3, df_old_3),
        ]

        # NEW SETUP
        vi_new_1 = ViewInfo.create("view1", ["id", "a"], [1, 2])
        df_new_1 = pd.DataFrame({"id": [1, 2], "a": ["x", "y"]})

        vi_new_2 = ViewInfo.create("view2", ["id", "b"], [10])
        df_new_2 = pd.DataFrame({"id": [10], "b": ["DIFFERENT"]})  # value change

        vi_new_4 = ViewInfo.create("view4", ["id", "d"], [99])
        df_new_4 = pd.DataFrame({"id": [99], "d": ["newrow"]})

        new = [
            (vi_new_1, df_new_1),
            (vi_new_2, df_new_2),
            (vi_new_4, df_new_4),
        ]

        comparison = ViewComparison(old, new)

        print("Created:", comparison.created)
        print("Deleted:", comparison.deleted)
        print("Same:", comparison.same)
        print("Modified:", comparison.modified)

        assert comparison.created == {"view4"}
        assert comparison.deleted == {"view3"}
        assert comparison.same == {"view1"}
        assert comparison.modified == {"view2"}
        print("✅ test_manual_dfs passed.")




NEW_SCHEMA = "new_schema"


def setup_sql_queries(dependencies: Dependencies):

    if not exists_schema(dependencies.cur, NEW_SCHEMA):

        new_schema(dependencies.cur, NEW_SCHEMA)
        copy_schema(dependencies.cur, "public", NEW_SCHEMA)

        # before im done i need to store old df state in sql. 
        #use pickle

        return {"detail": "Setup complete, can run sql queries from api."}

    # return {"detail" : "Setup was already previously completed, can run sql queries from api. If you wish to restart, please discard the sql queries from api call and then call this api function again" }
    raise SchemaAlreadyCreatedError("Setup was already previously completed, can run sql queries from api. If you wish to restart, please discard the sql queries from api call and then call this api function again")


# are sql queries active? did i already call setup_sql_queries and i can now run sql queries?
def active_sql_queries(dependencies: Dependencies):
    return {"active": exists_schema(dependencies.cur, NEW_SCHEMA)}


# discard sql queries, temp schema deleted
def discard_sql_queries(dependencies: Dependencies):

    if exists_schema(dependencies.cur, NEW_SCHEMA):
        drop_schema(dependencies.cur, NEW_SCHEMA)
        return {"detail": "SQL queries discarded (temprorary schema was deleted). Run setup from api to execute queries again"}

    raise SchemaDoesNotExistError("Nothing to discard, no sql queries were run , in fact no setup was run. ")


def run_sql_query(dependencies: Dependencies, queryString: str):

    return run_query(dependencies.cur, NEW_SCHEMA, queryString)






def get_views_and_df_from_schema(dependencies: Dependencies):
    """
    Fetches all view info entries from the views table and matches them
    with their corresponding DataFrame slices from the 'mytb' table.

    Returns:
        List of tuples: (ViewInfo, DataFrame)
    """
    view_infos = get_all_views_from_views_table(dependencies)

    # dependencies.cur.execute("SELECT * FROM mytb") 
    # rows = dependencies.cur.fetchall()
    # col_names = [desc[0] for desc in dependencies.cur.description] #BOOKMARK

    decoded_cur = execute_with_encoding( dependencies.cur, "SELECT * FROM mytb") 
    rows = decoded_cur.fetchall()
    col_names = [desc[0] for desc in decoded_cur.description] 

    table_df = pd.DataFrame(rows, columns=col_names)

    result = [
        (v, extract_view_df_from_table_df(view=v, table_df=table_df))
        for v in view_infos
    ]

    return result

#double change = changed after last excel --> db synv and in sql queries.
# so only loops through modified
def validate_no_double_changes_to_view(old_vs_new : ViewComparison):

    for view_name in old_vs_new.modified:

        # the only legit issue - in modified so we loop through modified just to throw errors otherwise everything should work fine...

        old_view_info = old_vs_new.old_dict[view_name][0]
        old_df = old_vs_new.old_dict[view_name][1]
        excel_df = None

        try:
            old_view_info.extract_df_from_excel_then_validate()  # 
            excel_df = old_view_info.excel_df # get the excel df, make sure its in valid format
        except:
            raise Exception(f"Double change. Trying to change sheet {view_name} because contents updated by sql queries but sheet {view_name} was moved/deleted or is in invalid format")

        if (not compare_dataframes_sorted(old_df, excel_df)): 
            raise Exception(f"""Double change. Trying to change sheet {view_name} because contents updated by sql queries but sheet {view_name}
                             was modified since last files<==>public schema sync and we dont want those changes to be lost so throw an error. """)


def submit_sql_queries(dependencies: Dependencies):

    set_search_path_to_schema(dependencies.cur, "public")
    old = get_views_and_df_from_schema(dependencies)

    set_search_path_to_schema(dependencies.cur, NEW_SCHEMA)
    new = get_views_and_df_from_schema(dependencies)

    old_vs_new = ViewComparison(old, new)
    
    # do we want to dump or fail ? based on modified!

    # try:
    assert_db_consistent(dependencies.cur)
    # except:
    #     raise Exception("SQL queries run resulted in inconsistent schema.")


    validate_no_double_changes_to_view(old_vs_new)

    dump_views(dependencies, [ view_and_df[0] for view_and_df in new if view_and_df[0].name in (old_vs_new.created | old_vs_new.modified ) ])

    new_schema("public")  # --> recreate public 
    copy_schema(dependencies.cur, NEW_SCHEMA, "public")  # new source of truth - new_schema copied to public

    # dump_views_and_table(dependencies, file_names)

    return {"detail": f"""submit_sql_queries successful. 
{[f"sheet {vi.name} in {vi.file_name} modified. " for vi in old_vs_new.modified]} 
Note: DB not updated! Please sync as soon as possible using update_db."""}
