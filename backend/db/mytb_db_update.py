from psycopg import sql

from sql_safe_strings.sql_safe_strings_db_queries import execute_with_encoding, mark_sql_needs_encoding

# runs the query. set COL_NAME_1 = RELEVANT_VAL1,COL_NAME_2 = RELEVANT_VAL2, COL_NAME_3 = RELEVANT_VAL3... where id = ID
def run_query_update_row_db(cur, changed_cols, relevant_values, cur_id):


    q = sql.SQL("UPDATE mytb SET {} where id = %s").format(
        sql.SQL(', ').join([
            sql.SQL("{} = {}").format(sql.Identifier(  mark_sql_needs_encoding(col)  ), sql.Placeholder())
            for col in changed_cols  
        ] + [sql.SQL("id = id")])
    )  # dynamically generate SET COL_NAME = %s, COL_NAME = %s,... etc.

    # the actual values of the changed columns in df
    execute_with_encoding(cur, q, relevant_values + [cur_id])  # set the relevant columns in the row with id = ID 


    print("ran query!")

# create row with just id filled in db
def create_new_rows_table_if_id_doesnt_exist(cur, ids):

    res = set()

    for id in ids:
        cur.execute("select 1 from mytb where id=%s", [id] )
        if cur.fetchone() == None: #if id doesnt exist in table...
            cur.execute("insert into mytb(id) values(%s)", [id])
            res.add(id)
    
    print(res)

    return res

    # can get all the ids and then check which ids arent there then insert.
    # but again performance isnt important so fuck it

        
def create_new_cols_table_if_they_dont_exist(cur, table_name: str, columns: list[str]) -> None:
    """
    Adds missing columns to the given PostgreSQL table.
    Assumes all columns are VARCHAR(100).

    Args:
        cur: A DB cursor.
        table_name: The name of the target table.
        columns: A list of column names to ensure exist in the table.
    """


    decoded_cur = execute_with_encoding (cur, """
        SELECT column_name
        FROM information_schema.columns
        WHERE table_name = %s AND table_schema = 'public';
    """, (table_name  ,))


    existing_columns = {list(row.values())[0] for row in decoded_cur.fetchall()}

    # Find and add new columns
    new_columns = [col for col in columns if col not in existing_columns]

    # print(existing_columns, columns, new_columns)

    for col in new_columns:
        alter_sql = sql.SQL("ALTER TABLE {table} ADD COLUMN {column} VARCHAR(100);").format( 
            table=sql.Identifier(  table_name  ),
            column=sql.Identifier(  mark_sql_needs_encoding(col)  )
        )
        execute_with_encoding(cur, alter_sql)
        # print(f"Added column: {col}")

    # if not new_columns:
    #     print("No new columns to add.")

    return new_columns

