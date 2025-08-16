import argparse
from contextlib import contextmanager
import os
import pandas as pd

from api.dependencies import get_db
from backend.db.db_lifecycle import finish_db, open_db
from backend.db.db_view_metadata_changes import create_empty_view, create_view
from backend.df.reformat_df import reformat_df
from backend.files.legal_excel import validate_excel_legal
from backend.view_info import ViewInfo  # psycopg3

from psycopg import sql

from sql_safe_strings.sql_safe_strings_db_queries import execute_with_encoding, mark_sql_needs_encoding






@contextmanager
def get_cur():
    conn = cur =None
    
    try:
        (conn, cur) = open_db("cdb")
        yield cur
        conn.commit()
    finally:
        finish_db(conn, cur)

def add_missing_columns(cur, table_name: str, columns: list[str]) -> None:
    """
    Adds missing columns to the given PostgreSQL table.
    Assumes all columns are VARCHAR(100).

    Args:
        cur: A DB cursor.
        table_name: The name of the target table.
        columns: A list of column names to ensure exist in the table.
    """


    # # Fetch existing columns from PostgreSQL
    # cur.execute("""
    #     SELECT column_name
    #     FROM information_schema.columns
    #     WHERE table_name = %s AND table_schema = 'public';
    # """, (table_name,)) #BOOKMARK

    decoded_cur = execute_with_encoding ("""
        SELECT column_name
        FROM information_schema.columns
        WHERE table_name = %s AND table_schema = 'public';
    """, ( mark_sql_needs_encoding(table_name)  ,)) 
    
    existing_columns = {row[0] for row in decoded_cur.fetchall()}

    # Find and add new columns
    new_columns = [col for col in columns if col not in existing_columns]

    # for col in new_columns:
    #     alter_sql = sql.SQL("ALTER TABLE {table} ADD COLUMN {column} VARCHAR(100);").format( #BOOKMARK
    #         table=sql.Identifier(table_name),
    #         column=sql.Identifier(col)
    #     )
    #     cur.execute(alter_sql)
    #     print(f"Added column: {col}")

    for col in new_columns:
        alter_sql = sql.SQL("ALTER TABLE {table} ADD COLUMN {column} VARCHAR(100);").format( 
            table=sql.Identifier(  mark_sql_needs_encoding(table_name)  ),
            column=sql.Identifier(  mark_sql_needs_encoding(col)  )
        )
        execute_with_encoding(cur, alter_sql)
        print(f"Added column: {col}")

    if not new_columns:
        print("No new columns to add.")

        

# === Parse command-line arguments ===
parser = argparse.ArgumentParser(description="Create PostgreSQL table from Excel file")
parser.add_argument("excel_path", help="Path to the Excel file")
args = parser.parse_args()
excel_path = args.excel_path



TABLE_NAME = "mytb"

with get_cur() as cur:
    
    # === Step 1: Open Excel file and inspect ===
    with pd.ExcelFile(excel_path) as excel_file:
        sheet_names = excel_file.sheet_names
        
        for sheet_name in sheet_names:

            df = reformat_df(excel_file.parse(sheet_name))
            validate_excel_legal(df)

            # === Step 2: Extract metadata ===
            columns = df.columns.tolist()
            file_name = os.path.basename(excel_path).split('.')[0]

            view_info = ViewInfo.create(name = sheet_name , col_names=columns, ids=[], file_name=file_name )

            # === Step 2: Connect to PostgreSQL and fetch existing columns ===
            add_missing_columns(cur, TABLE_NAME, columns)
            create_view(cur, view_info)

