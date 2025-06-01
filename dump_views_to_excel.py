import pandas as pd
import psycopg2
from psycopg2 import sql
from legal_excel import validate_excel_legal
from db_lifecycle import *
from handle_views import change_ids
from reformat import *
from openpyxl import load_workbook
import subprocess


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
    return reorder_df_so_id_is_first(pd.DataFrame(cur.fetchall(), columns=[desc[0] for desc in cur.description]))

# dump any view(including the entire table intself into a file with name = view_name.xlsx)
def dump_view_to_file(cur, view_name):
    excel_file_name = view_name + ".xlsx"

    df = get_view_from_db(cur, view_name)
    df.to_excel(excel_file_name, index=False)
    change_excel_file_from_ltr_to_rtl(excel_file_name)


#select all the views with certain file name 
def get_views_of_file(cur, file_name):
    cur.execute("select name from views where file_name = %s", (file_name,))
    return [x[0] for x in list(cur.fetchall())]


# dump a db into a file by looping through views of file and converting to excel using an excelwriter transaction
def dump_db_to_file(cur, input_file_name, output_file_name):
    excel_file_name = output_file_name + ".xlsx"
    view_names = get_views_of_file(cur, input_file_name)

    with pd.ExcelWriter(excel_file_name, engine='openpyxl', mode='w') as writer:
        for view_name in view_names:
            df = get_view_from_db(cur, view_name)
            df.to_excel(writer, sheet_name=view_name, index=False)

    change_excel_file_from_ltr_to_rtl(excel_file_name)

#loop through files and dump the file from db(a.k.a all the view relavent to file as sheets in file )
# +++ the table itself as a file
def dump_all_views_and_table(cur, view_infos):

    # all the views of certain file name. we are not using  a proper files table, so to get the names of files we loop through the view_infos = pairs of view, file name
    file_names = set([ v[1] for v in view_infos ])

    for file_name in file_names:
        print("file_version_dir\\" + file_name.split("\\")[-1])
        dump_db_to_file(cur, file_name, "file_version_dir\\" + file_name.split("\\")[-1]) # this is the file controlled by the program and git. used for version control
        dump_db_to_file(cur, file_name, file_name) #these are the user excels. these are the excels users can see change etc.

    subprocess.run(["git", "commit","-a", "-m", "whats up! commit message!"],cwd="file_version_dir" , check=True)

    # print(file_names)

    # for view_name, file_name in view_infos:
    #     dump_view_to_db(cur, view_name, file_name)

    dump_view_to_file(cur, "mytb")


#for every file name, loop through all views relavent to that filename and do shit.