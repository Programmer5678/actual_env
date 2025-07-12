import pandas as pd
from api import dependencies
from api.dependencies import Dependencies
from backend.df.df_helpers import compare_dataframes_sorted
from backend.domain_errors import SchemaAlreadyCreatedError, SchemaDoesNotExistError
from backend.files.dump_views_to_excel import dump_views, dump_views_and_table, get_view_from_db
from backend.view_helpers import get_all_views_from_views_table
from copy_schema import copy_schema, drop_schema, exists_schema, new_schema, run_query, set_search_path_to_schema

import pickle

from tests.fixtures.file_related_fixtures.sheet_classes import extract_view_df_from_table_df


NEW_SCHEMA = "new_schema"



def setup_sql_queries(dependencies : Dependencies):

    if not exists_schema( dependencies.cur , NEW_SCHEMA ):
        
        new_schema( dependencies.cur , NEW_SCHEMA )
        copy_schema(dependencies.cur, "public", NEW_SCHEMA)

        # before im done i need to store old df state in sql. 
        #use pickle







        set_search_path_to_schema(dependencies.cur, NEW_SCHEMA)
        dependencies.cur.execute("select * from mytb")
        df = pd.DataFrame(dependencies.cur.fetchall(), columns=[desc.name for desc in dependencies.cur.description])

        blob = pickle.dumps(df)

        dependencies.cur.execute("""
            CREATE TABLE old_mytb (
                id SERIAL PRIMARY KEY,
                df_blob BYTEA
            )
        """)


        # Step 3: Insert the pickled DataFrame into the table
        dependencies.cur.execute(
            "INSERT INTO old_mytb (df_blob) VALUES (%s)",
            (blob,)
        )










        return { "detail" : "Setup complete, can run sql queries from api." }
    
    # return {"detail" : "Setup was already previously completed, can run sql queries from api. If you wish to restart, please discard the sql queries from api call and then call this api function again" }
    raise SchemaAlreadyCreatedError("Setup was already previously completed, can run sql queries from api. If you wish to restart, please discard the sql queries from api call and then call this api function again")

# are sql queries active? did i already call setup_sql_queries and i can now run sql queries?
def active_sql_queries(dependencies: Dependencies):
    return { "active" : exists_schema(dependencies.cur, NEW_SCHEMA ) } 

# discard sql queries, temp schema deleted
def discard_sql_queries(dependencies : Dependencies):

    if exists_schema( dependencies.cur , NEW_SCHEMA ):
        drop_schema( dependencies.cur, NEW_SCHEMA )
        return {"detail" : "SQL queries discarded (temproary schema was deleted). Run setup from api to execute queries again"}
    
    raise SchemaDoesNotExistError("Nothing to discard, no sql queries were run , in fact no setup was run. ")


def run_sql_query(dependencies : Dependencies, queryString : str):
    
    return run_query(dependencies.cur, NEW_SCHEMA, queryString )





# the sql queries do not translate directly to the actual db, instead they update the excel files that changed
# (including creating new files etc.)
# run update_db to actually update the db
def submit_sql_queries(dependencies : Dependencies):

    set_search_path_to_schema(dependencies.cur, NEW_SCHEMA)

    view_infos =  get_all_views_from_views_table( dependencies ) 







    dependencies.cur.execute("SELECT df_blob FROM old_mytb WHERE id = 1")
    blob = dependencies.cur.fetchone()[0]

    # Unpickle to get the original mytb DataFrame snapshot from start of sql queries  
    old_mytb_df = pickle.loads(blob)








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

    for vi in view_infos:

        old_view_df = extract_view_df_from_table_df(view=vi, table_df=old_mytb_df)
        new_view_df = get_view_from_db(dependencies.cur, vi.name)
        
        if ( not compare_dataframes_sorted(old_view_df, new_view_df ) ):
            modified_views.add(vi)

    dump_views(dependencies, modified_views)

    # dump_views_and_table(dependencies, file_names)

    return {"detail" : "submit_sql_queries api call"}