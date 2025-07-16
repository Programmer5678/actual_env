import pandas as pd
import psycopg
from api import dependencies
from api.dependencies import Dependencies
from backend.df.df_helpers import compare_dataframes_sorted
from backend.domain_errors import SchemaAlreadyCreatedError, SchemaDoesNotExistError
from backend.files.dump_views_to_excel import dump_views, dump_views_and_table, get_view_from_db
from backend.view_helpers import get_all_views_from_views_table
from copy_schema import copy_schema, drop_schema, exists_schema, new_schema, run_query, set_search_path_to_schema

import pickle

from tests.assert_request_worked_as_expected.db_consistent import assert_db_consistent
from tests.fixtures.file_related_fixtures.sheet_classes import extract_view_df_from_table_df


NEW_SCHEMA = "new_schema"


def setup_sql_queries(dependencies: Dependencies):

    if not exists_schema(dependencies.cur, NEW_SCHEMA):

        new_schema(dependencies.cur, NEW_SCHEMA)
        copy_schema(dependencies.cur, "public", NEW_SCHEMA)

        # before im done i need to store old df state in sql. 
        #use pickle

        set_search_path_to_schema(dependencies.cur, NEW_SCHEMA)
        dependencies.cur.execute("select * from mytb")
        df = pd.DataFrame(dependencies.cur.fetchall(), columns=[desc.name for desc in dependencies.cur.description])

        blob = pickle.dumps(df)

        dependencies.cur.execute("""
                                 
            DROP SCHEMA IF EXISTS old_mytb CASCADE;
                                 
            CREATE SCHEMA old_mytb;
                                 
            CREATE TABLE old_mytb.old_mytb (
                id SERIAL PRIMARY KEY,
                df_blob BYTEA
            )
                                 
        """)

        # Step 3: Insert the pickled DataFrame into the table
        dependencies.cur.execute(
            "INSERT INTO old_mytb.old_mytb (df_blob) VALUES (%s)",
            (blob,)
        )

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


# the sql queries do not translate directly to the actual db, instead they update the excel files that changed
# (including creating new files etc.)
# run update_db to actually update the db
def submit_sql_queries(dependencies: Dependencies):

    dependencies.cur.execute("SELECT df_blob FROM old_mytb.old_mytb WHERE id = 1")
    blob = dependencies.cur.fetchone()[0]

    # Unpickle to get the original mytb DataFrame snapshot from start of sql queries  
    old_mytb_df = pickle.loads(blob)

    old_view_infos = get_all_views_from_views_table(dependencies)  # get views from public schema

    set_search_path_to_schema(dependencies.cur, NEW_SCHEMA)
    new_view_infos = get_all_views_from_views_table(dependencies)

    # deleted_view_infos = 

    try:
        assert_db_consistent(dependencies.cur)
    except:
        raise Exception("SQL queries run resulted in inconsistent schema.")

    #updated by sql --> compare original sheets(from previous git version) to sql db
    # --> the problem is ... is current sql schema was built on original schema 
    # --> so this acts as an update_db + submit_sql_queries. shouldnt be possible
    # or should it? what if  file is locked for example and updated but has nothing to do with
    # the update_db in request 
    #updated in meantime --> compare original sheets to current sheets(git diff tbh)

    # to get the modified files we git revert to previous version, get all the files  then compare with the 
    # new_view_df = Sheet(vi, new_db_df).sheet_df - like the new sheets based on schema v1.

    #lets set this straight. get all the files ''

    modified_views = set()

    for vi in new_view_infos:

        try:
            old_view_df = extract_view_df_from_table_df(view=vi, table_df=old_mytb_df)

        except psycopg.errors.UndefinedTable:

            # why extract from new viewinfos though? what if added columns and rows? shouldnt it be possible?
            # or not? in which scenario do i want to create columns in views?
            # if view is newly created --> it is 'modifed'
            continue

        new_view_df = get_view_from_db(dependencies.cur, vi.name)

        if (compare_dataframes_sorted(old_view_df, new_view_df)):
            continue

        modified_views.add(vi)

        try:
            vi.extract_df_from_excel_then_validate()
            new_excel_df = vi.excel_df
        except:
            raise Exception(f"Trying to change sheet {vi.name} because contents updated by sql queries but sheet {vi.name} is in invalid format")

        if (not compare_dataframes_sorted(new_excel_df, new_view_df)):
            raise Exception(f"""Trying to change sheet {vi.name} because contents updated by sql queries but sheet {vi.name}
                             was modified since last files<==>public schema sync and we dont want those changes to be lost so throw an error. """)

        #fail dump if  doesnt match original file....

    dump_views(dependencies, modified_views)

    new_schema("public")  # --> recreate public 
    copy_schema(dependencies.cur, NEW_SCHEMA, "public")  # new source of truth - we public according to new schema

    # dump_views_and_table(dependencies, file_names)

    return {"detail": f"""submit_sql_queries successful. 
{[f"sheet {vi.name} in {vi.file_name} modified. " for vi in modified_views]} 
Note: DB not updated! Please sync as soon as possible using update_db."""}
