from psycopg import sql
from backend.db.utils import get_df_from_cursor
from sql_safe_strings.sql_safe_strings_db_queries import execute_with_encoding, mark_sql_needs_encoding

# get the coloumn names of a table or view
def get_col_names_from_table_or_view(cur, name):

    # cur.execute("""SELECT column_name
    #             FROM information_schema.columns
    #             WHERE table_name = %s
    #             """, (name ,)) #BOOKMARK
    
    decoded_cur = execute_with_encoding(cur, """SELECT column_name
                FROM information_schema.columns
                WHERE table_name = %s
                """, ( mark_sql_needs_encoding(name) ,)) 
    
    print("debug: ", cur.fetchall())
    exit(-1)

    return set(r.column_name for r in decoded_cur.fetchall())
    
# get number of views from information_schema. table_type=view --> only views. 
# table_schema = public --> only the views with our current schema
def get_number_of_views_in_db(cur):
    cur.execute("""
    SELECT table_name, table_type
    FROM information_schema.tables
    where table_type = 'VIEW' and table_schema=current_schema() 
    """)

    f= cur.fetchall()
 

    return len(f)

# are the number of views (actual views in schema) consistent with number of views in views table?
def is_num_views_consistent_db(cur):
    cur.execute("select name from views")
    n_views_based_on_views_tb = len(cur.fetchall())
    n_views_db = get_number_of_views_in_db(cur)

    print(n_views_based_on_views_tb, n_views_db)

    return n_views_based_on_views_tb == n_views_db


# for each view in views table check if the view ids and col_names are consistnet
# by actually querying select from view etc.
def are_db_listings_in_views_table_consistent(cur):

    cur.execute("select * from views")
    views_df = get_df_from_cursor(cur)
    for row in views_df.itertuples(index=False):

        col_names_from_db = get_col_names_from_table_or_view(cur, row.name)
        if col_names_from_db != set(row.col_names):
            print("col names inconsistency between: ", col_names_from_db, " and ", set(row.col_names) )
            return False

        # cur.execute( sql.SQL("select id from {view_name}").format(view_name=sql.Identifier(row.name))) #BOOKMARK
        # ids = set(r.id for r in cur.fetchall())

        decoded_cur = execute_with_encoding( cur,
                         sql.SQL("select id from {view_name}").format(view_name=sql.Identifier( mark_sql_needs_encoding(row.name)  ))) 
        ids = set(r.id for r in decoded_cur.fetchall())

        if ids != set(row.ids):
            print("row.name inconsistency between: ", ids, " and ", set(row.ids) )
            return False

    return True


#assert consistency in in of itself. not in relation to fixtures, files. 
#Just that views table matches the actual views
def assert_db_consistent(cur):
    assert is_num_views_consistent_db(cur) #this test is crucial because otherwise it may think view exists
    # even though it doesnt in views table when querying select ... from view_name !!!
    assert are_db_listings_in_views_table_consistent(cur)
