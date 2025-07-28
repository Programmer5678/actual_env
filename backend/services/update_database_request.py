import time
import pandas as pd
from pandas import DataFrame
from psycopg import sql
from api import dependencies
from backend.df.df_helpers import compare_dataframes_sorted
from backend.files.excel_git import git_commit
from backend.files.legal_excel import validate_excel_legal, validate_files, validate_sheets, validate_view_metadata_matches_sheet_perfectly
from backend.db.db_lifecycle import *
from backend.db.db_view_metadata_changes import *
from backend.db.mytb_db_update import run_query_update_row_db
from backend.df.reformat_df import *
from backend.files.dump_views_to_excel import *
from backend.domain_errors import *
from backend.files.fn_to_excel_fn import file_name_to_excel_file_name

from api.dependencies import Dependencies
from backend.files.sync.sync_contexts import AfterSyncFowardRequestContext, DangerousContext, SyncFowardRequestContext
from backend.files.sync.sync_funcs import sync_back_to_share, sync_foward_to_local
from backend.view_helpers import get_all_views_from_views_table
from tests.fixtures.file_related_fixtures.sheet_classes import Sheet


# compare original_row and row to decide which columns are updated
def get_what_column_value_pairs_are_updated(original_row, row, df_columns):

    cur_id = row['id']

    f = lambda col: (col != 'id' and row[col] != original_row[col].values[0]) #theses need update of course   
    # but what about the ones with current empty value. as in deleted

    # col == 'id' --> irrelevant we don't need to set it.
    # if the col for that id doesn't exist (original_row.empty) then relevant.
    # if there is mismatch --> so need an update then relevant
    changed_cols = list(filter(f, df_columns))
    relevant_values = list(row.loc[changed_cols])

    return (changed_cols, relevant_values)

def get_original_row_with_id(cur_id, original_db_df):

    # Usage inside your function:
    original_row = original_db_df.loc[original_db_df['id'] == cur_id]

    if original_row.empty:
        raise IdNotFoundInTableError(f"id '{cur_id}' exists in Excel but not in the database table.")

    return original_row










def validate_no_double_changes(original_row, changed_cols, relevant_values, cur, cur_id):
    """
    Validates that no conflicting double changes exist in the DB for the given row update.
    Raises DoubleChangeError if a conflicting update is found.
    """
    for col, new_val in zip(changed_cols, relevant_values):
        cur.execute(
            sql.SQL("SELECT {col_name} FROM mytb WHERE id = %s")
                .format(col_name=sql.Identifier(col)),
            (cur_id,)
        )

        current_val_in_db = cur.fetchone()[0]
        original_val = original_row[col].values[0]

        if (
            new_val != current_val_in_db and
            new_val != original_val and
            current_val_in_db != original_val
        ):
            raise DoubleChangeError(
                f"""Double change detected for id={cur_id}, column={col}: 
                original='{original_val}', DB='{current_val_in_db}', attempted update='{new_val}'"""
            )

def update_database_based_on_df(original_db_df, df, cur):
    """
    For each row in df:
    - Check which columns were modified
    - Validate against double changes
    - Apply changes to the database
    """
    for _, row in df.iterrows():
        cur_id = row['id']
        original_row = get_original_row_with_id(cur_id, original_db_df)

        changed_cols, relevant_values = get_what_column_value_pairs_are_updated( #check if excel sheet changes table col
            #, not if the sheet should change in this column in this request
            original_row, row, df.columns
        )

        print("\n\n\nChanged cols:\n\n\n", changed_cols)

        if not changed_cols:
            continue

        validate_no_double_changes(original_row, changed_cols, relevant_values, cur, cur_id)
        run_query_update_row_db(cur, changed_cols, relevant_values, cur_id)



def update_database_based_on_excel_one_view(original_db_df, cur, view_info):

    view_info.extract_df_from_excel_then_validate()
    update_database_based_on_df(original_db_df, view_info.excel_df, cur)


def update_database_based_on_all_excels(original_db_df, cur, view_infos):


    for view_info in view_infos:
        # print(view_name)
        update_database_based_on_excel_one_view(original_db_df, cur, view_info)




def get_modified_files(view_infos, dependencies):
    """
    Loops through view_infos, compares each Excel view (original content)
    with the current version from the database, and returns a set of filenames
    that have been modified.
    """
    modified_files = set()

    for vi in view_infos:
        # Each vi contains the original content of the Excel sheet as a DataFrame
        old_view_df = vi.excel_df

        # Fetch the up-to-date view data from the database by name
        new_view_df = get_view_from_db(dependencies.cur, vi.name)

        # Compare the original Excel view with the current DB view
        if not compare_dataframes_sorted(old_view_df, new_view_df):
            # If they differ, mark this file as modified
            modified_files.add(vi.file_name)

    return modified_files


def update_database_real(dependencies : Dependencies):


    dependencies.cur.execute("select * from mytb") 
    original_db_df = get_view_from_db(dependencies.cur, "mytb")

    view_infos =  get_all_views_from_views_table(dependencies )

    # we need EVERYTHING from the views table anyways because we gotta validate...
    
    file_names = set([view_info.file_name for view_info in view_infos])
    validate_files(file_names, dependencies.file_version_dir)
    validate_sheets(dependencies, file_names)  

    update_database_based_on_all_excels(original_db_df, dependencies.cur, view_infos)


    modified_files = set()
    for vi in view_infos:
        old_view_df = vi.excel_df
        # new_view_df = Sheet(vi, new_db_df).sheet_df 
        # new_db_df = get_view_from_db(dependencies.cur, "mytb")
        new_view_df = get_view_from_db(dependencies.cur, vi.name)


        if ( not compare_dataframes_sorted(old_view_df, new_view_df ) ):
            modified_files.add( vi.file_name )

    # print("modified_files: ",  modified_files )

    dump_views_and_table(dependencies, modified_files)




























def update_database(dependencies : Dependencies):


    # Uses SyncFowardRequestContext to wrap changes in git commits (with rollback/debugging support).
    with SyncFowardRequestContext(dependencies):



        read_only_files = sync_foward_to_local(dependencies)
        print("read_only_files: ", read_only_files)


        with AfterSyncFowardRequestContext(dependencies, read_only_files):
            print("should be locked")
            time.sleep(50)

            dependencies.cur.execute("select * from mytb") 
            original_db_df = get_view_from_db(dependencies.cur, "mytb")

            view_infos =  get_all_views_from_views_table(dependencies )

            # we need EVERYTHING from the views table anyways because we gotta validate...
            
            file_names = set([view_info.file_name for view_info in view_infos])
            validate_files(file_names, dependencies.file_version_dir)
            validate_sheets(dependencies, file_names)  

            update_database_based_on_all_excels(original_db_df, dependencies.cur, view_infos)





            modified_files = get_modified_files(view_infos, dependencies) 
            print("modified_files: ",  modified_files )

            
            error_files = set(read_only_files) & modified_files
            if error_files:
                raise ModifiedReadOnlyFile(f"The following files: \n {error_files} \nhave been impacted by api request but are locked by Excel - so cant write to them. Abortted.")

            
            dump_views_and_table(dependencies, modified_files)


            with DangerousContext(dependencies, read_only_files):
                sync_back_to_share(dependencies, read_only_files)

        
# def update_database(dependencies : Dependencies):  
#     execute_func_that_accesses_db( lambda cur: update_database_inner(cur, file_version_dir), dependencies.db_name)


# update_database("file_version_dir")