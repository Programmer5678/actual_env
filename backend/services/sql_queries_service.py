from api import dependencies
from api.dependencies import Dependencies
from backend.domain_errors import SchemaAlreadyCreatedError, SchemaDoesNotExistError
from copy_schema import drop_schema, exists_schema, new_schema, run_query, set_search_path_to_schema

NEW_SCHEMA = "new_schema"

def setup_sql_queries(dependencies : Dependencies):

    if not exists_schema( dependencies.cur , NEW_SCHEMA ):
        new_schema( dependencies.cur , NEW_SCHEMA )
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
    
    set_search_path_to_schema(dependencies.cur, NEW_SCHEMA)
    return run_query(dependencies.cur, queryString )

    