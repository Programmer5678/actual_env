from api.dependencies import Dependencies
from api.models.schemas import DeleteViews
from psycopg import sql

from backend.domain_errors import ModifiedReadOnlyFile
from backend.files.dump_views_to_excel import dump_db_to_file
from backend.request_context import request_context
from sql_safe_strings.sql_safe_strings_db_queries import execute_with_encoding, mark_sql_needs_encoding

def validate_views_exist(
    delete_views: DeleteViews,
    dependencies: Dependencies 
):
    dependencies.cur.execute(
        "SELECT COUNT(*) FROM views WHERE name = ANY(%s)",
        (delete_views.names,)  # a list or tuple works here
    )

    count = list(dependencies.cur.fetchone().values())[0]
    if count != len(delete_views.names):
        raise Exception("passed in views that dont even exist")

# delete from views table. drop view. dump to file with changes
def delete_views_core( delete_views: DeleteViews,
    dependencies: Dependencies ):

    dependencies.cur.execute(
            "DELETE FROM views WHERE name = ANY(%s)",
            (delete_views.names,)  # For PostgreSQL
        )
        
    for view_name in delete_views.names:
        execute_with_encoding(
            dependencies.cur,
            sql.SQL("DROP VIEW {}").format(sql.Identifier( mark_sql_needs_encoding(view_name) ))
        )

    dump_db_to_file(dependencies, delete_views.local_file_name )


def delete_views_service(
    delete_views: DeleteViews,
    dependencies: Dependencies 
):
    validate_views_exist(delete_views, dependencies)

    with request_context(dependencies) as read_only_files:

        if delete_views.local_file_name in read_only_files:
            raise ModifiedReadOnlyFile(
                f"Trying to modify read-only file: {delete_views.local_file_name}"
            )

        delete_views_core( delete_views, dependencies )
        