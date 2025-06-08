from db_lifecycle import *
from domain_errors import *
from view_info import ViewInfo, WhatToFill


def get_ids_from_view(cur, view_name):
    cur.execute("select ids from views where name = %s", (view_name,))
    return cur.fetchone()[0]

#make sure not adding duplicate ids...
def validate_dup_ids(ids, view_name):
    if len(ids) > len(set(ids)):
        raise DuplicateIdsInInputError(f"Duplicate ids in the updated ids {ids} of view {view_name}")

# this function updates the views and the table storing the filters(columns, ids-->where id = ...) in the views
def change_ids_of_view(cur, ids, view_name):

    validate_dup_ids(ids, view_name) 

    table_views_are_based_on_name = "mytb"

    print("ids ", ids)
    cur.execute("update views set ids = %s where name = %s ", (ids, view_name)) #changes the table storing the view
    
    cur.execute("select col_names from views where name = %s", (view_name,))
    col_names = cur.fetchone()[0]

    print("colNames: ", col_names)
    print("ids: ", ids)
    print("view_name: ", view_name)

    cur.execute(sql.SQL("drop view {view}").format(
        view=sql.Identifier(view_name)
    ))

    query = sql.SQL("CREATE OR REPLACE VIEW {view} AS SELECT {cols} FROM {table} WHERE id = ANY(ARRAY[{ids}])").format(
        view=sql.Identifier(view_name),
        cols=sql.SQL(', ').join(map(sql.Identifier, col_names)),
        table=sql.Identifier(table_views_are_based_on_name),
        ids=sql.SQL(",").join(sql.Literal(id) for id in ids)
    )

    cur.execute(query) #change the view itself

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

    dependencies.cur.execute("select * from views")

    def f( row ):

        res = ViewInfo(row.name, WhatToFill(col_names=False, ids=False, file_name=False))

        for k, v in row._asdict().items():
            setattr(res, k, v)

        res.set_file_version_dir(dependencies.file_version_dir)

        return res

    return [ f(row) for row in dependencies.cur.fetchall() ]


