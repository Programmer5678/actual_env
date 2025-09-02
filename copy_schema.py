import os
from dotenv import load_dotenv
import psycopg
from psycopg import sql

from api.models.schemas import RunSQLQueryResponse

# Database connection parameters

SOURCE_SCHEMA = 'public'
TARGET_SCHEMA = 'new_schema'

def get_params():

    load_dotenv()

    return {
    "host": "127.0.0.1",
    "dbname": "cdb",
    "user": "codya",
    "password": os.getenv("DB_PASSWORD"),
    "port": 5432,
}


def connect_db(params):
    """Connect to the PostgreSQL database and return the connection."""
    return psycopg.connect(**params)


def exists_schema(cur, schema_name):
    cur.execute(
        "SELECT 1 FROM information_schema.schemata WHERE schema_name = %s",
        (schema_name,)
    )
    return cur.fetchone() is not None
    

def new_schema(cur, schema_name):
    """
    Create the target schema if it does not already exist.
    """
    cur.execute(f"CREATE SCHEMA {schema_name}")

def drop_schema(cur, schema_name):
    cur.execute(
        sql.SQL("DROP SCHEMA {} CASCADE").format(
            sql.Identifier(schema_name)
        )
    )

def get_tables_in_schema(conn, schema_name):
    """
    Retrieve a list of table names in the given schema.
    """
    with conn.cursor() as cur:
        cur.execute(
            "SELECT tablename FROM pg_tables WHERE schemaname = %s",
            (schema_name,),
        )
        tables = [list( row.values() )[0] for row in cur.fetchall()]
    return tables


def copy_table_structure(conn, source_schema, target_schema, table_name):
    """
    Create a new table in the target schema with the same structure
    as the source table, including columns, constraints, indexes, etc.
    """
    with conn.cursor() as cur:
        cur.execute(
            f"""
            CREATE TABLE {target_schema}.{table_name} (LIKE {source_schema}.{table_name} INCLUDING ALL)
            """
        )
    conn.commit()


def copy_table_data(conn, source_schema, target_schema, table_name):
    """
    Copy all rows from the source table to the corresponding target table.
    """
    with conn.cursor() as cur:
        cur.execute(
            f"""
            INSERT INTO {target_schema}.{table_name}
            SELECT * FROM {source_schema}.{table_name}
            """
        )
    conn.commit()




def set_search_path_to_schema(cur, target_schema):
    # Set search_path to target_schema
    cur.execute(f"SET search_path TO {target_schema};")




def copy_views(conn, source_schema, target_schema):
    """
    Copy all views from source_schema to target_schema.
    It sets search_path to target_schema before creating each view.
    Assumes view definitions use unqualified table names.
    """
    with conn.cursor() as cur:
        # Get all views and their definitions in source schema
        cur.execute(
            """
            SELECT viewname, definition
            FROM pg_views
            WHERE schemaname = %s
            """,
            (source_schema,),
        )
        views = cur.fetchall()

        print(f"Found {len(views)} views in schema '{source_schema}'.")

        # Set search_path to target_schema
        cur.execute(f"SET search_path TO {target_schema};")

        for viewname, definition in views:
            print(f"Creating view '{viewname}' in '{target_schema}'...")
            # Compose the CREATE VIEW statement for the target schema
            create_view_sql = f"CREATE VIEW {viewname} AS {definition};"
            cur.execute(create_view_sql)

        conn.commit()
    print("All views copied successfully.")



def copy_schema(conn, source_schema, target_schema):
    """
    Copy all tables and their data from source_schema to target_schema.
    """
    # Ensure target schema exists

    with conn.cursor() as cur:
        drop_schema(cur, target_schema)
        new_schema(cur, target_schema)
    conn.commit()

    # Get all tables from source schema
    tables = get_tables_in_schema(conn, source_schema)
    print(f"Found {len(tables)} tables in schema '{source_schema}'.")

    # For each table, copy structure and data
    for table in tables:

        print(f"Copying table '{table}' structure...")
        copy_table_structure(conn, source_schema, target_schema, table)

        print(f"Copying data for table '{table}'...")
        copy_table_data(conn, source_schema, target_schema, table)

    copy_views(conn, source_schema, target_schema)

    print("Schema copy completed successfully.")


import psycopg
from tabulate import tabulate
import pydoc


def run_query(cur, schema, query):

    set_search_path_to_schema(cur, schema)

    res = RunSQLQueryResponse(rows=None, headers=None, error_msg=None)

    try:
        cur.execute(query)

        if cur.description:
            res.rows = cur.fetchall()
            res.headers = [desc[0] for desc in cur.description]


    except psycopg.Error as e:
        res.error_msg = f"Query failed!\nError message: {e}\n"

    return res


def print_query_res( query_res ):

    if query_res.error_msg :
        print( f"\033[91m{query_res.error_msg}\033[0m" )

    pydoc.pager( tabulate(query_res.rows, query_res.headers , tablefmt="psql") )    



# def main():
#     # Connect to the database
#     with connect_db(get_params()) as conn:
#         copy_schema(conn, SOURCE_SCHEMA, TARGET_SCHEMA)

#         with conn.cursor() as cur:
#             print_query_res( run_query(cur, "select * from view1") )

#         conn.commit()

        
# main()

























def get_tables_in_schema(cur, schema_name):
    """
    Retrieve a list of table names in the given schema.
    """
    cur.execute(
        "SELECT tablename FROM pg_tables WHERE schemaname = %s",
        (schema_name,),
    )
    return [row[0] for row in cur.fetchall()]


def copy_table_structure(cur, source_schema, target_schema, table_name):
    """
    Create a new table in the target schema with the same structure
    as the source table, including columns, constraints, indexes, etc.
    """
    cur.execute(
        f"""
        CREATE TABLE {target_schema}.{table_name} 
        (LIKE {source_schema}.{table_name} INCLUDING ALL)
        """
    )


def copy_table_data(cur, source_schema, target_schema, table_name):
    """
    Copy all rows from the source table to the corresponding target table.
    """
    cur.execute(
        f"""
        INSERT INTO {target_schema}.{table_name}
        SELECT * FROM {source_schema}.{table_name}
        """
    )


def copy_views(cur, source_schema, target_schema):
    """
    Copy all views from source_schema to target_schema.
    Assumes view definitions use unqualified table names.
    """
    cur.execute(
        """
        SELECT viewname, definition
        FROM pg_views
        WHERE schemaname = %s
        """,
        (source_schema,),
    )
    views = cur.fetchall()

    print(f"Found {len(views)} views in schema '{source_schema}'.")

    # Set search_path to target_schema
    cur.execute(f"SET search_path TO {target_schema};")

    for viewname, definition in views:
        print(f"Creating view '{viewname}' in '{target_schema}'...")
        create_view_sql = f"CREATE VIEW {viewname} AS {definition};"
        cur.execute(create_view_sql)

    print("All views copied successfully.")


def copy_schema(cur, source_schema, target_schema):

    """
    Copy all tables and their data from source_schema to target_schema.
    Assumes target_schema already exists.
    """
    # Get all tables from source schema
    tables = get_tables_in_schema(cur, source_schema)
    print(f"Found {len(tables)} tables in schema '{source_schema}'.")

    for table in tables:
        print(f"Copying structure for table '{table}'...")
        copy_table_structure(cur, source_schema, target_schema, table)

        print(f"Copying data for table '{table}'...")
        copy_table_data(cur, source_schema, target_schema, table)

    copy_views(cur, source_schema, target_schema)
    print("Schema copy completed successfully.")
