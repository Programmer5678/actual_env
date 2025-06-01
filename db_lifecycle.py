import psycopg2
from psycopg2 import sql

def open_db():

    # Connect to the PostgreSQL database
    conn = psycopg2.connect(
        host="localhost",
        database="cdb",
        user="codya",
        password="030103"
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