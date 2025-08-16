from psycopg import sql

from sql_safe_strings.sql_safe_strings_db_queries import execute_with_encoding, mark_sql_needs_encoding

# runs the query. set COL_NAME_1 = RELEVANT_VAL1,COL_NAME_2 = RELEVANT_VAL2, COL_NAME_3 = RELEVANT_VAL3... where id = ID
def run_query_update_row_db(cur, changed_cols, relevant_values, cur_id):



    # q = sql.SQL("UPDATE mytb SET {} where id = %s").format(
    #     sql.SQL(', ').join([
    #         sql.SQL("{} = {}").format(sql.Identifier(col), sql.Placeholder())
    #         for col in changed_cols  #BOOKMARK
    #     ] + [sql.SQL("id = id")])
    # )  # dynamically generate SET COL_NAME = %s, COL_NAME = %s,... etc.

    # # the actual values of the changed columns in df
    # cur.execute(q, relevant_values + [cur_id])  # set the relevant columns in the row with id = ID 


    q = sql.SQL("UPDATE mytb SET {} where id = %s").format(
        sql.SQL(', ').join([
            sql.SQL("{} = {}").format(sql.Identifier(  mark_sql_needs_encoding(col)  ), sql.Placeholder())
            for col in changed_cols  
        ] + [sql.SQL("id = id")])
    )  # dynamically generate SET COL_NAME = %s, COL_NAME = %s,... etc.

    # print(q)
    # print(q.as_string())
    # exit(-1)

    # the actual values of the changed columns in df
    execute_with_encoding(q, relevant_values + [cur_id])  # set the relevant columns in the row with id = ID 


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