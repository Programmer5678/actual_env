from db_lifecycle import *
from domain_errors import *
from view_info import ViewInfo, WhatToFill


def get_ids_from_view(cur, view_name):
    cur.execute("select ids from views where name = %s", (view_name,))
    return cur.fetchone()[0]

# Raise if a list contains duplicates, with a specific label for the item type
def validate_no_duplicates(items, item_label, view_name):   
    if len(items) > len(set(items)):
        raise DuplicateIdsInInputError(
            f"Duplicate {item_label} found in the updated {item_label} {items} of view '{view_name}'"
        )

# Validate that the list of IDs contains no duplicates
def validate_unique_ids(ids, view_name):
    validate_no_duplicates(ids, "IDs", view_name)

# Validate that the list of column names contains no duplicates
def validate_unique_column_names(col_names, view_name):
    validate_no_duplicates(col_names, "column names", view_name)

def recreate_view(cur, view_info):

    cur.execute(sql.SQL("drop view {view}").format(
        view=sql.Identifier(view_info.name)
    ))

    query = sql.SQL("CREATE VIEW {view} AS SELECT {cols} FROM mytb WHERE id = ANY(ARRAY[{ids}]::integer[])").format(
        view=sql.Identifier(view_info.name),
        cols=sql.SQL(', ').join(map(sql.Identifier, view_info.col_names)),
        ids=sql.SQL(",").join(sql.Literal(id) for id in view_info.ids)
    )

    cur.execute(query) #change the view itself

# this function updates the views and the table storing the filters(columns, ids-->where id = ...) in the views
def change_ids_of_view(cur, ids, view_name):

    validate_unique_ids(ids, view_name) 
    cur.execute("update views set ids = %s where name = %s ", (ids, view_name)) #changes the table storing the view
    
    view_info =  ViewInfo(view_name, WhatToFill(col_names = True), cur)
    view_info.ids = ids

    print("colNames: ", view_info.col_names)
    print("ids: ", ids)
    print("view_name: ", view_name)

    recreate_view(cur, view_info )


# this function updates the views and the table storing the filters(columns, ids-->where id = ...) in the views
def change_col_names_of_view(cur, col_names, view_name):

    validate_unique_column_names(col_names, view_name) 

    print("col_names and view_name: ", col_names, view_name)
    cur.execute("update views set col_names = %s where name = %s ", (col_names, view_name)) #changes the table storing the view
    

    view_info =  ViewInfo(view_name, WhatToFill(ids = True), cur)
    view_info.col_names = col_names

    recreate_view(cur, view_info )

    cur.execute(
        sql.SQL("select * from {view}").format(
            view=sql.Identifier(view_name), 
        )
    )

#no rows - just file_name and view name
def create_empty_view(cur, view_info):
    # Create an empty view: no rows, just structure
    cur.execute(
        sql.SQL("CREATE VIEW {view} AS SELECT FROM mytb WHERE false").format(
            view=sql.Identifier(view_info.name), 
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
    change_ids_of_view(cur, view_info.ids, view_info.name)
    change_col_names_of_view(cur, view_info.col_names, view_info.name)


# CREATE OR REPLACE VIEW {view_name} AS
# SELECT {col1, col2 ,....} --> from views.col_names
# FROM some_table
# WHERE id = {id1, id2, id3, ... } ---> from views.ids

# (conn, cur) = open_db()
# change_ids(cur, [1, 2,3,4,5 ,6,7,8], 'viewtest')
# finish_db(conn, cur)


def is_shared_info(id, col_name, cur):
    cur.execute("select * from views where %s = ANY(ids) and %s = ANY(col_names)", (id, col_name) )
    return len( cur.fetchmany(size=2) ) == 2 # at least 2 rows share this information


def get_all_views_from_views_table(dependencies):
    """
    Fetches all rows from the 'views' table and returns a list of ViewInfo objects.

    Args:
        dependencies: An object that provides necessary dependencies,
                      including a database cursor `cur` and a `file_version_dir`.

    Returns:
        List[ViewInfo]: A list of ViewInfo instances representing all views in the DB.
    """

    # Execute SQL query to select all records from the 'views' table
    dependencies.cur.execute("select * from views")

    def f(row):
        """
        Converts a single database row into a ViewInfo object.

        - Initializes ViewInfo with the row's 'name' and a WhatToFill object
          indicating that col_names, ids, and file_name should NOT be filled via DB.
          (They will be set manually below.)
        - Copies all attributes from the row into the ViewInfo instance.
        - Sets the file version directory on the ViewInfo.
        """
        res = ViewInfo(row.name, WhatToFill(col_names=False, ids=False, file_name=False))

        # Copy all columns from the row dict to the ViewInfo instance
        for k, v in row._asdict().items():
            setattr(res, k, v)

        # Set the directory where Excel files versions are stored
        res.set_file_version_dir(dependencies.file_version_dir)

        return res

    # Fetch all rows from the cursor, transform each into ViewInfo, and return the list
    return [f(row) for row in dependencies.cur.fetchall()]



