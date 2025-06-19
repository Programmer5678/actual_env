from excel_to_json import create_new_rows_table_if_id_doesnt_exist
from db_lifecycle import *
from handle_views import change_ids_of_view, get_ids_from_view
from dump_views_to_excel import dump_db_to_file
from excel_git import git_commit_based_on_dependencies
from typing import List
from api.models.schemas import ChangeIdsSheet, ChangeIdsResponse
from change_ids_excel_table_result_class import ChangeIdsExcelTableResult


def remove_dups(what_to):
    """
    Remove duplicates from the 'ids' list of each dict in the input list.

    Args:
        what_to (list of dict): Each dict contains:
            - "ids": list of IDs (possibly with duplicates)
            - "view_name": name of the view

    Returns:
        list of dict: Same structure as input but with duplicates removed from "ids",
        preserving original order.
    """
    return [
        {
            "ids": list(dict.fromkeys(w["ids"])),  # preserve order, remove duplicates
            "view_name": w["view_name"]
        }
        for w in what_to
    ]


# def change_ids_excel_table(cur, w: ChangeIdsSheet) -> ChangeIdsExcelTableResult:
#     """
#     Update the database to reflect new IDs for a given view and create any missing rows in the main table.

#     Args:
#         cur: Database cursor.
#         w (ChangeIdsSheet): Contains:
#             - ids: list of IDs to set for the view (duplicates should be removed already).
#             - view_name: the name of the view to update.

#     Returns:
#         ChangeIdsExcelTableResult with updated ids, view_name, and file_name.
#     """
#     create_new_rows_table_if_id_doesnt_exist(cur, w.ids)
#     change_ids_of_view(cur, w.ids, w.view_name)
#     cur.execute("select file_name from views where name = %s", (w.view_name,))
#     file_name = cur.fetchone()[0]

#     return ChangeIdsExcelTableResult(w.ids, w.view_name, file_name)

def change_ids_excel_table(cur, w ) -> ChangeIdsExcelTableResult:
    """
    Update the database to reflect new IDs for a given view and create any missing rows in the main table.

    Args:
        cur: Database cursor.
        w (dict): Contains:
            - "ids": list of IDs to set for the view (duplicates should be removed already).
            - "view_name": the name of the view to update.

    Behavior:
        - Ensures that all IDs exist in the main table 'mytb' (via create_new_rows_table_if_id_doesnt_exist).
        - Overwrites the IDs stored in the 'views' table for the given view.
        - Updates the SQL view itself to select rows with the specified IDs.
        - Fetches the filename associated with the view for downstream file dumping.

    Returns:
        dict with keys:
            - "msg": confirmation message of update.
            - "file_name": name of the Excel file linked to this view.
    """
    create_new_rows_table_if_id_doesnt_exist(cur, w["ids"])
    change_ids_of_view(cur, w["ids"], w["view_name"])
    cur.execute("select file_name from views where name = %s", (w["view_name"],))
    file_name = cur.fetchone()[0]

    return ChangeIdsExcelTableResult(w["ids"], w["view_name"], file_name )


def change_ids_in_excel(dependencies, what_to_change: List[ChangeIdsSheet]):
    """
    For each view in the list, update the IDs in the database and then dump the updated data to
    corresponding Excel files, finally committing the changes to Git.

    Args:
        dependencies: dependencies.cur includes Database cursor.
        what_to_change (List[ChangeIdsSheet]): Each item contains:
            - ids: list of IDs for the view.
            - view_name: name of the view to update.

    Returns:
        str: aggregated detail message summarizing all changes.
    """
    results = [change_ids_excel_table(dependencies.cur, w) for w in what_to_change]
    r = ChangeIdsResponse.constructor(results)

    for file_name in r.get_file_names():
        dump_db_to_file(dependencies, file_name)

    git_commit_based_on_dependencies(r.detail, dependencies)

    return r



def add_ids_in_excel(dependencies, what_to_add, *, allow_dups_in_input=False):
    """
    Add new IDs to views, appending them to existing IDs, and update the database accordingly.

    Args:
        cur: Database cursor.
        what_to_add (list of dict): Each dict contains:
            - "ids": list of IDs to add.
            - "view_name": name of the view to update.
        allow_dups_in_input (bool): If True, duplicates in the input IDs are allowed but will be removed
                                    before writing to the DB to maintain data integrity.

    Behavior:
        - Retrieves current IDs for each view from the database.
        - Concatenates new IDs to existing ones.
        - Optionally removes duplicates from the combined list before updating.
        - Updates the views and dumps changes via change_ids_in_excel.
    """

    dependencies.cur.execute("select * from views where name = 'view1'")
    print(dependencies.cur.fetchall())
    print(what_to_add)
    def f(w):
        old_ids = get_ids_from_view( dependencies.cur, w["view_name"] )
        return {"ids": old_ids + w["ids"], "view_name": w["view_name"]}


    what_to_change = [f(w) for w in what_to_add]    
    # If input may contain duplicates, clean them before updating DB
    final_data = remove_dups(what_to_change) if allow_dups_in_input else what_to_change

    return change_ids_in_excel(dependencies, final_data)


def add_ids_in_excel_allow_dups_in_input(dependencies, what_to_add):
    """
    Convenience wrapper around add_ids_in_excel to allow duplicates in the input.

    Args:
        cur: Database cursor.
        what_to_add (list of dict): Same as in add_ids_in_excel.

    Returns:
        Result of add_ids_in_excel with allow_dups_in_input=True.
    """
    return add_ids_in_excel(dependencies, what_to_add, allow_dups_in_input=True)


def change_ids_in_excel_allow_dups_in_input(dependencies, what_to_change):
    """
    Wrapper to clean duplicates from input before calling change_ids_in_excel.

    Args:
        cur: Database cursor.
        what_to_change (list of dict): Same as in change_ids_in_excel.

    Behavior:
        Removes duplicates before applying the changes.
    """
    return change_ids_in_excel(dependencies, remove_dups(what_to_change), )


# remove ids from views (by subtracting given ids from current ones)
# then updates the views, updates the table (mytb), and dumps changes to the relevant excel files
def remove_ids_in_excel(dependencies, what_to_remove):

    # for each view: get current ids, remove any ids listed in w["ids"]
    what_to_change = [
        {
            "ids": list(dict.fromkeys(
                id_ for id_ in get_ids_from_view(dependencies.cur, w["view_name"]) if id_ not in w["ids"]
            )),
            "view_name": w["view_name"]
        }
        for w in what_to_remove
    ]

    # apply the changes (updates views, table, excel files, and commits)
    return change_ids_in_excel(dependencies, what_to_change)



def mucking_around():
    # Usage example:

    (conn, cur) = open_db()

    # Example call to add IDs, allowing duplicates in input but removing them before DB update
    # add_ids_in_excel_allow_dups_in_input(cur, [
    #     {"ids": [1, 66, 101, 666, 111], "view_name": "viewtest"},
    #     {"ids": [6666, 66666, 666666], "view_name": VIEW1_NAME}
    # ])

    remove_ids_in_excel(cur, [
        {"ids": [66, 666], "view_name": "viewtest"},
        {"ids": [6666, 66666, 666666], "view_name": VIEW1_NAME}
    ])

    finish_db(conn, cur)
