import psycopg2
from psycopg2 import sql
import os
from dotenv import load_dotenv
load_dotenv()


def open_db():

    # Connect to the PostgreSQL database
    conn = psycopg2.connect(
        host="localhost",
        database="cdb",
        user="codya",
        password=os.getenv("DB_PASSWORD")
    )

    # Create a cursor to execute SQL
    cur = conn.cursor()

    # cur.execute("SELECT column_name, data_type, is_nullable from information_schema.columns where table_name='mytb'")

    return (conn, cur)



def finish_db(conn, cur):
    # commit changes
    conn.commit()

    # Clean up
    cur.close()
    conn.close()

def execute_func_that_accesses_db( func ):
    (conn, cur) = open_db()
    res = func(cur)
    finish_db(conn, cur)
    return res

