import psycopg
from psycopg import sql
import os
from dotenv import load_dotenv
from psycopg.rows import namedtuple_row


load_dotenv()


def open_db(db_name):

    print("psycopg.__version__: ", psycopg.__version__)

    # Connect to the PostgreSQL database
    conn = psycopg.connect(
        host="127.0.0.1",
        dbname=db_name,
        user="codya",
        port=5432,
        password=os.getenv("DB_PASSWORD")
    )

    # Create a cursor to execute SQL
    cur = conn.cursor(row_factory=namedtuple_row)

    # cur.execute("SELECT column_name, data_type, is_nullable from information_schema.columns where table_name='mytb'")

    return (conn, cur)



def finish_db(conn, cur):

    # Clean up
    cur.close()
    conn.close()


def execute_func_that_accesses_db( func , db_name ):
    (conn, cur) = open_db(db_name)
    res = func(cur)
    finish_db(conn, cur)
    return res