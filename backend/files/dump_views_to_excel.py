import pandas as pd
import psycopg
from psycopg import sql
from backend.files.legal_excel import validate_excel_legal
from backend.db.db_lifecycle import *
from backend.db.db_view_metadata_changes import change_and_validate_ids_view
from backend.df.reformat_df import *
from openpyxl import load_workbook
import backend.files.excel_git as excel_git
from backend.files.excel_git import git_commit_based_on_dependencies
from backend.files.fn_to_excel_fn import file_name_to_excel_file_name

from backend.db.get_view_names_of_file_from_views_table import get_view_names_of_file_from_views_table

from backend.db.utils import get_df_from_cursor


#as name says, reorder the df columns so that id column is first
def reorder_df_so_id_is_first(df):
    cols = df.columns.tolist()
    cols.remove('id')
    return df[['id'] + cols]

#loop through worksheets using loadworkboox and modify ltr --> rtl
def change_excel_file_from_ltr_to_rtl(excel_file_name):
    wb = load_workbook(excel_file_name)
   
    for ws in wb.worksheets:
        ws.sheet_view.rightToLeft = True

    wb.save(excel_file_name)

#get a dataframe representing a view by querying "select * from view" :)
def get_view_from_db(cur, view_name):
    cur.execute( sql.SQL("select * from {view}").format(view=sql.Identifier(view_name)) ) 
    return reorder_df_so_id_is_first( get_df_from_cursor(cur) )

# dump any view(including the entire table in itself into a file with name = view_name.xlsx)
def dump_view_to_file(dependencies, view_name, file_name):
    excel_file_name = file_name_to_excel_file_name(file_name, dependencies.file_version_dir)

    df = get_view_from_db(dependencies.cur, view_name)
    
    with pd.ExcelWriter(excel_file_name, engine='openpyxl', mode='w') as writer:
        df.to_excel(writer, index=False)

    change_excel_file_from_ltr_to_rtl(excel_file_name)


def dump_views_with_pd_excel_writer(cur, view_names, writer):
    for view_name in view_names:
        df = get_view_from_db(cur, view_name)
        df.to_excel(writer, sheet_name=view_name, index=False)

# dump a db into a file by looping through views of file and converting to excel using an excelwriter transaction
def dump_db_to_file(dependencies, file_name):
    excel_file_name = file_name_to_excel_file_name(file_name, dependencies.file_version_dir) 
    view_names = get_view_names_of_file_from_views_table(dependencies.cur, file_name)

    with pd.ExcelWriter(excel_file_name, engine='openpyxl', mode='w') as writer:
        dump_views_with_pd_excel_writer(dependencies.cur, view_names, writer)

    change_excel_file_from_ltr_to_rtl(excel_file_name)

#loop through files and dump the file from backend.db(a.k.a all the view relavent to file as sheets in file )
# +++ the table itself as a file
def dump_all_views_and_table(dependencies, file_names):


    for file_name in file_names:
        dump_db_to_file(dependencies, file_name) #these are the user excels. these are the excels users can see change etc.

    dump_view_to_file(dependencies, "mytb",  "mytb" )

    git_commit_based_on_dependencies("whats up! commit message!", dependencies)


