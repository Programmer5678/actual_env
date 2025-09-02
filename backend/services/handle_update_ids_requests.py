# handle_ids.py should focus on the manipulation of IDs as higher-level business logic — 
# how to add, remove, or change IDs across views, applying those changes to views 
# and main tables, and how that fits into workflows like Excel syncing.

from backend.db.mytb_db_update import create_new_rows_table_if_id_doesnt_exist
from backend.db.db_lifecycle import *
from backend.db.db_view_metadata_changes import change_and_validate_ids_view
from backend.db.utils import get_file_names_matching_views
from backend.domain_errors import ModifiedReadOnlyFile
from backend.request_context import request_context
from backend.view_helpers import get_ids_from_view
from backend.files.dump_views_to_excel import dump_db_to_file
from typing import List
from api.models.schemas import UpdateColsSheet, UpdateIdsSheet, ChangeIdsResponse
from backend.db.change_ids_excel_table_result_class import ChangeIdsExcelTableResult


def remove_dups(what_to: List[UpdateIdsSheet]) -> List[UpdateIdsSheet]:
    """
    Remove duplicates from the 'ids' list of each UpdateIdsSheet in the input list.

    Args:
        what_to (List[UpdateIdsSheet]): Each item contains:
            - ids: list of IDs (possibly with duplicates)
            - view_name: name of the view

    Returns:
        List[UpdateIdsSheet]: Same structure as input but with duplicates removed from 'ids',
        preserving original order.
    """
    return [
        UpdateIdsSheet(
            ids=list(dict.fromkeys(w.ids)),  # preserve order, remove duplicates
            view_name=w.view_name
        )
        for w in what_to
    ]



def change_ids_excel_table(cur, w: UpdateIdsSheet) -> ChangeIdsExcelTableResult:
    """
    Update the database to reflect new IDs for a given view and create any missing rows in the main table.
    change_and_validate_ids_view raises domain error if any duplicates

    Args:
        cur: Database cursor.
        w (UpdateIdsSheet): Contains:
            - ids: list of IDs to set for the view (duplicates should be removed already).
            - view_name: the name of the view to update.

    Returns:
        ChangeIdsExcelTableResult with updated ids, view_name, and file_name.
    """
    create_new_rows_table_if_id_doesnt_exist(cur, w.ids)
    change_and_validate_ids_view(cur, w.ids, w.view_name) 
    cur.execute("select file_name from views where name = %s", (w.view_name,))
    file_name = list(cur.fetchone().values())[0]

    return ChangeIdsExcelTableResult(w.ids, w.view_name, file_name)

def change_ids_in_excel_core(dependencies, what_to_change: List[UpdateIdsSheet]):
    """
    For each view in the list, update the IDs in the database and then dump the updated data to
    corresponding Excel files, finally committing the changes to Git.

    Args:
        dependencies: dependencies.cur includes Database cursor.
        what_to_change (List[UpdateIdsSheet]): Each item contains:
            - ids: list of IDs for the view.
            - view_name: name of the view to update.

    Returns:
        str: aggregated detail message summarizing all changes.
    """
    results = [change_ids_excel_table(dependencies.cur, w) for w in what_to_change]
    r = ChangeIdsResponse.constructor(results)

    for file_name in r.get_file_names():
        dump_db_to_file(dependencies, file_name)

    return r


def check_no_readonly_files_modified_ids(dependencies, updates: List[UpdateIdsSheet], read_only_files):
    """
    Ensure we are not modifying any read-only files.
    
    Args:
        dependencies: Object containing database cursor and other context.
        updates: List of updates we plan to apply (each has a view_name).
        read_only_files: Iterable of file names that must not be modified.
    
    Raises:
        ModifiedReadOnlyFile: If any file that is about to be changed is read-only.
    """

    # Extract the names of all views we plan to update
    views_to_update = [c.view_name for c in updates]

    # Get all file names corresponding to these views
    files_to_update = get_file_names_matching_views(dependencies.cur, views_to_update)

    # Find intersection with read-only files
    error_files = set(read_only_files) & set(files_to_update)

    # Raise an error if we are about to modify any read-only file
    if error_files:
        raise ModifiedReadOnlyFile(f"Trying to modify read-only files: {error_files}")
    







def change_ids_in_excel(dependencies, what_to_change: List[UpdateIdsSheet]):

    with request_context( dependencies ) as read_only_files:

        check_no_readonly_files_modified_ids(dependencies, what_to_change, read_only_files )  
        return change_ids_in_excel_core(dependencies, what_to_change)



#for each UpdateIdsSheet get all the ids NOT in what_to_remove --> so new ids = ids in sheet - ids_to_remove
#thats how we convert what_to_remvoe to what_to_change
def convert_what_to_remove_to_what_to_change(what_to_remove: List[UpdateIdsSheet], cursor) -> List[UpdateIdsSheet]:

    def f(w: UpdateIdsSheet):
        new_ids = [
            id_ for id_ in get_ids_from_view(cursor, w.view_name) 
            if id_ not in w.ids
        ] # get all the ids not in view already
        new_ids = list(dict.fromkeys(new_ids))  # remove dups but keep order
        return UpdateIdsSheet(ids=new_ids, view_name=w.view_name)

    return [f(w) for w in what_to_remove]

    


# For each "change", queries old_ids in view --> then adds to the UpdateIdsSheet.ids (new ids to add)
# Also remove duplicates depending on remove_duplicates value
def convert_what_to_add_to_what_to_change(what_to_add: List[UpdateIdsSheet], cursor, remove_duplicates=False) -> List[UpdateIdsSheet]:

    def f(w: UpdateIdsSheet) -> UpdateIdsSheet:
        old_ids = get_ids_from_view(cursor, w.view_name)
        return UpdateIdsSheet(ids=old_ids + w.ids, view_name=w.view_name)

    what_to_change_with_dups = [f(w) for w in what_to_add]

    # If input may contain duplicates, clean them before updating DB
    return remove_dups(what_to_change_with_dups) if remove_duplicates else what_to_change_with_dups
        

def add_ids_in_excel(dependencies, what_to_add: List[UpdateIdsSheet], *, allow_dups_in_input=False):
    """
    Add new IDs to views, appending them to existing IDs, and update the database accordingly.

    Args:
        dependencies: Contains database cursor.
        what_to_add (List[UpdateIdsSheet]): Each item contains:
            - ids: list of IDs to add.
            - view_name: name of the view to update.
        allow_dups_in_input (bool): If True, duplicates in the input IDs are allowed but will be removed
                                    before writing to the DB to maintain data integrity.
    """

    return change_ids_in_excel(dependencies, convert_what_to_add_to_what_to_change(what_to_add, dependencies.cur,
    remove_duplicates = allow_dups_in_input)  )




def add_ids_in_excel_allow_dups_in_input(dependencies, what_to_add: List[UpdateIdsSheet]):
    """
    Convenience wrapper around add_ids_in_excel to allow duplicates in the input.
    """
    return add_ids_in_excel(dependencies, what_to_add, allow_dups_in_input=True)









def change_ids_in_excel_allow_dups_in_input(dependencies, what_to_change: List[UpdateIdsSheet]):
    """
    Wrapper to clean duplicates from input before calling change_ids_in_excel.
    """
    return change_ids_in_excel(dependencies, remove_dups(what_to_change))









# Remove IDs from views (by subtracting given IDs from current ones)
# Then updates the views, updates the table (mytb), and dumps changes to the relevant Excel files
def remove_ids_in_excel(dependencies, what_to_remove: List[UpdateIdsSheet]):
    """
    For each view: get current IDs, subtract w.ids, update views.
    """

    what_to_change = convert_what_to_remove_to_what_to_change(what_to_remove, dependencies.cur)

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
