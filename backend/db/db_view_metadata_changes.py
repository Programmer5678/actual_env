# handle_views.py should focus on the views themselves — how they are created, validated, updated, and queried
#  at the DB schema or metadata level.


from backend.db.db_lifecycle import *
from backend.domain_errors import *
from backend.view_helpers import validate_unique_column_names, validate_unique_ids
from backend.view_info import ViewInfo, WhatToFill
from sql_safe_strings.sql_safe_strings_db_queries import execute_with_encoding, mark_sql_needs_encoding



def recreate_view(cur, view_info):


    execute_with_encoding(cur, sql.SQL("drop view {view}").format(
        view=sql.Identifier( mark_sql_needs_encoding(view_info.name)  )
    ))

    # #BOOKMARK
    # cur.execute(sql.SQL("drop view {view}").format(
    #     view=sql.Identifier(view_info.name)
    # ))

    query = sql.SQL("CREATE VIEW {view} AS SELECT {cols} FROM mytb WHERE id = ANY(ARRAY[{ids}]::integer[])").format(
        view=sql.Identifier(  mark_sql_needs_encoding(view_info.name)  ),
        cols=sql.SQL(', ').join(map(sql.Identifier,     [ mark_sql_needs_encoding(col) for col in view_info.col_names]   )),
        ids=sql.SQL(",").join(sql.Literal(id) for id in view_info.ids)
    )

    #BOOKMARK
    execute_with_encoding(cur, query) #change the view itself

# this function updates the views and the table storing the filters(columns, ids-->where id = ...) in the views
def change_and_validate_ids_view(cur, ids, view_name):

    validate_unique_ids(ids, view_name) 
    cur.execute("update views set ids = %s where name = %s ", (ids, view_name)) #changes the table storing the view
    
    view_info =  ViewInfo(view_name, WhatToFill(col_names = True), cur) #get the view from views table 
    view_info.ids = ids #set to the new ids 

    recreate_view(cur, view_info ) #recreate the view according to view_info


# this function updates the views and the table storing the filters(columns, ids-->where id = ...) in the views
def change_col_names_of_view(cur, col_names, view_name):

    validate_unique_column_names(col_names, view_name) 

    print("col_names and view_name: ", col_names, view_name)
    cur.execute("update views set col_names = %s where name = %s ", (col_names, view_name)) #changes the table storing the view
    

    view_info =  ViewInfo(view_name, WhatToFill(ids = True), cur) 
    view_info.col_names = col_names

    recreate_view(cur, view_info )


#no rows - just file_name and view name
def create_empty_view(cur, view_info):
    # Create an empty view: no rows, just structure

    # #BOOKMARK
    # cur.execute(
    #     sql.SQL("CREATE VIEW {view} AS SELECT FROM mytb WHERE false").format(
    #         view=sql.Identifier(view_info.name), 
    #     )
    # )

    execute_with_encoding( cur, 
        sql.SQL("CREATE VIEW {view} AS SELECT FROM mytb WHERE false").format(
            view=sql.Identifier( mark_sql_needs_encoding(view_info.name)), 
        )
    )


    # Update the 'views' table with empty arrays and a file name
    cur.execute(
        """
        insert into views
        values(%s, ARRAY[]::varchar[], ARRAY[]::int[], %s)
        """,
        (view_info.name, view_info.file_name)
    )



def create_view(cur, view_info):
    create_empty_view(cur, view_info)
    change_and_validate_ids_view(cur, view_info.ids, view_info.name)
    change_col_names_of_view(cur, view_info.col_names, view_info.name)



