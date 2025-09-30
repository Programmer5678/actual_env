from typing import List
from zipfile import BadZipFile
import pandas as pd
from psycopg import sql
from backend.files.legal_excel import validate_excel_legal
from backend.db.db_lifecycle import *
from backend.db.db_view_metadata_changes import change_and_validate_ids_view
from backend.df.reformat_df import *
from openpyxl import load_workbook
import backend.files.excel_git as excel_git
from backend.files.fn_to_excel_fn import file_name_to_excel_file_name

from backend.db.get_view_names_of_file_from_views_table import get_view_names_of_file_from_views_table

from backend.db.utils import get_df_from_cursor
import msvcrt

from backend.view_info import ViewInfo
from sql_safe_strings.sql_safe_strings_db_queries import execute_with_encoding, mark_sql_needs_encoding
from sql_safe_strings.sql_safe_strings_encode_decode import decode_sql_safe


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
def get_view_from_db(cur, view_name, encode=True):

    decoded_cur = execute_with_encoding(cur, 
                                        sql.SQL("select * from {view}")
                                        .format(view=sql.Identifier(  mark_sql_needs_encoding(view_name) if encode else view_name ))
                                        )
    

    
    return reorder_df_so_id_is_first( get_df_from_cursor(decoded_cur) )


def get_mytb_from_db(cur):
    return get_view_from_db(cur, "mytb", encode=False)


# def is_file_locked(filepath):

#     try: 
#         with open(filepath, "r"):
#             pass
#     except:
#         raise Exception("filepath doesnt exist or isnt readable...")

#     try:
#         # Try to open file for read+write without truncating it
#         with open(filepath, "r+"):
#             pass
#         return False  # File is not locked
#     except:
#         return True  # Likely locked (e.g., by Excel)



def decode_and_dump_df_to_excel(df, writer, sheet_name=None, index=False):

<<<<<<< HEAD

    # decoded_df = df.copy() # decode_sql_safe(df)
    # decoded_df.columns = [ decode_sql_safe(c) for c in decoded_df.columns ]

    # if sheet_name: 
    #     decoded_sheet_name = decode_sql_safe(sheet_name) # decode sheet name before dumping to excels
    #     decoded_df.to_excel(writer, sheet_name=decoded_sheet_name, index=False)
    # else:
    #     decoded_df.to_excel(writer, index=False)

=======
    decoded_df = df.copy() # decode_sql_safe(df)
    decoded_df.columns = [ decode_sql_safe(c) for c in decoded_df.columns ]
>>>>>>> master

    if sheet_name: 
        df.to_excel(writer, sheet_name=sheet_name, index=False)
    else:
        df.to_excel(writer, index=False)



# dump any view(including the entire table in itself into a file with name = view_name.xlsx)
def dump_view_to_file(dependencies, view_name, file_name, encode=True):
    excel_file_name = file_name_to_excel_file_name(file_name, dependencies.file_version_dir)


    df = get_view_from_db(dependencies.cur, view_name, encode=encode)

    # if is_file_locked(excel_file_name):
    #     raise Exception(f"excel file {excel_file_name} is locked")
    
    with pd.ExcelWriter(excel_file_name, engine='openpyxl', mode='w') as writer:

        decode_and_dump_df_to_excel(df, writer, index=False)

    change_excel_file_from_ltr_to_rtl(excel_file_name)


def dump_views_with_pd_excel_writer(cur, view_names, writer):
    for view_name in view_names:
        df = get_view_from_db(cur, view_name)
        # print(df)
        decode_and_dump_df_to_excel(df, writer, sheet_name=view_name, index=False)


# dump a db into a file by looping through views of file and converting to excel using an excelwriter transaction
def dump_db_to_file(dependencies, file_name):
    excel_file_name = file_name_to_excel_file_name(file_name, dependencies.file_version_dir) 
    view_names = get_view_names_of_file_from_views_table(dependencies.cur, file_name)

    # if is_file_locked(excel_file_name):
    #     raise Exception(f"excel file {excel_file_name} is locked")


    dependencies.cur.execute("select * from views")
    print(dependencies.cur.fetchall())

    dependencies.cur.execute('select * from "view1_xxx_dmlldzE"')
    print(dependencies.cur.fetchall())

    exit(-1)

    with pd.ExcelWriter(excel_file_name, engine='openpyxl', mode='w') as writer:
        dummy_df = pd.DataFrame()
        dummy_df.to_excel(writer, sheet_name="Dummy", index=False)
        dump_views_with_pd_excel_writer(dependencies.cur, view_names, writer)
        exit(-1)
        print(excel_file_name)

    

    change_excel_file_from_ltr_to_rtl(excel_file_name)

#loop through files and dump the file from backend.db(a.k.a all the view relavent to file as sheets in file )
# +++ the table itself as a file
def dump_views_and_table(dependencies, file_names):


    for file_name in file_names:
        dump_db_to_file(dependencies, file_name) #these are the user excels. these are the excels users can see change etc.

    dump_view_to_file(dependencies, "mytb",  "mytb", encode=False )



def dump_views(dependencies, views : List[ViewInfo] ):

    for vi in views:

        print("Dumping view: ", vi.name)

        try:

            with pd.ExcelWriter(vi.excel_file_name, engine='openpyxl', mode='a', if_sheet_exists='replace') as writer: 

                dump_views_with_pd_excel_writer( 
                    cur = dependencies.cur,
                    view_names = [vi.name],
                    writer = writer
                )

        except BadZipFile:

            with pd.ExcelWriter(vi.excel_file_name, engine='openpyxl', mode='w') as writer: 

                dump_views_with_pd_excel_writer( 
                    cur = dependencies.cur,
                    view_names = [vi.name],
                    writer = writer
                )



