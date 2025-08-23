

from contextlib import contextmanager
from api.dependencies import Dependencies
from api.models.schemas import ChangeColsResponse, UpdateColsSheet
from backend.db.change_ids_excel_table_result_class import ChangeColsExcelTableResult
from backend.db.db_view_metadata_changes import change_col_names_of_view
from backend.db.mytb_db_update import create_new_cols_table_if_they_dont_exist
from backend.db.utils import get_file_names_matching_views
from backend.domain_errors import ModifiedReadOnlyFile
from backend.files.dump_views_to_excel import dump_db_to_file
from backend.request_context import request_context



def check_no_readonly_files_is_modified_cols(dependencies, update: UpdateColsSheet, read_only_files):

    # Extract the names of all views we plan to update
    file_to_update = list(get_file_names_matching_views(dependencies.cur, [update.view_name] )) [0]

    if file_to_update in read_only_files:
        raise ModifiedReadOnlyFile(f"Trying to modify read-only file: {file_to_update}")



def change_cols_in_excel_core ( what_to_change: UpdateColsSheet, dependencies: Dependencies):

    create_new_cols_table_if_they_dont_exist(dependencies.cur, "mytb", what_to_change.cols)  # if cols dont exist anywhere - create them
    change_col_names_of_view(dependencies.cur, what_to_change.cols, what_to_change.view_name) #change the columns in view

    file_name = list(get_file_names_matching_views(dependencies.cur, [what_to_change.view_name] ))[0] # get the relevant file

    dump_db_to_file(dependencies, file_name)  #dump to the file

    #change the response model ChangeColsResponse
    return ChangeColsResponse.constructor(ChangeColsExcelTableResult(what_to_change.cols, what_to_change.view_name, file_name) )



# change to cols in excel
def change_cols_in_excel(what_to_change: UpdateColsSheet, dependencies: Dependencies):
    
    with request_context( dependencies ) as read_only_files: # open request context - sync foward, lock, sync back etc.
        check_no_readonly_files_is_modified_cols(dependencies, what_to_change, read_only_files )   
        # make sure we arent trying to modify read-only files
        return change_cols_in_excel_core(what_to_change, dependencies ) 





