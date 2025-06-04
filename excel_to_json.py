import pandas as pd
import psycopg2
from psycopg2 import sql
from legal_excel import validate_excel_legal, validate_files, validate_sheets, validate_view_matches_sheet_perfectly
from db_lifecycle import *
from handle_views import *
from reformat import *
from dump_views_to_excel import *
from domain_errors import *
from fn_to_excel_fn import file_name_to_excel_file_name


def validate_excel_superset(excel_columns, table_columns):
    if not table_columns <= excel_columns:
        print("Excel columns:", excel_columns)
        print("Table (view) columns:", table_columns)
        raise Exception("Excel columns must be a superset of the view's columns.")


def create_table(cursor, table_name, excel_columns):
    # Drop the table if it exists
    cursor.execute(sql.SQL("DROP TABLE IF EXISTS {tbl}").format(tbl=sql.Identifier(table_name)))

    # Create the new table with 'id' as primary key
    cursor.execute(sql.SQL("CREATE TABLE {tbl} (id INT PRIMARY KEY)").format(tbl=sql.Identifier(table_name)))

    # Add remaining columns
    for col_name in excel_columns:
        if col_name == "id":
            continue
        cursor.execute(sql.SQL("ALTER TABLE {tbl} ADD COLUMN {col} VARCHAR(100)")
                       .format(tbl=sql.Identifier(table_name),
                               col=sql.Identifier(col_name)))



#inserts based
def insert_based_on_df_old(df2, cur):

    q = sql.SQL("insert into mytb values({})").format(
        sql.SQL(', ').join(sql.Placeholder() * len(list(df2.columns)))  # placeholders count based on df2 columns
    )

    for row in df2.itertuples(index=False):
        print(q, list(row))
        cur.execute(q, list(row))


# runs the query. set COL_NAME_1 = RELEVANT_VAL1,COL_NAME_2 = RELEVANT_VAL2, COL_NAME_3 = RELEVANT_VAL3... where id = ID
def run_query_update_row_db(cur, changed_cols, relevant_values, cur_id):
    q = sql.SQL("UPDATE mytb SET {} where id = %s").format(
        sql.SQL(', ').join([
            sql.SQL("{} = {}").format(sql.Identifier(col), sql.Placeholder())
            for col in changed_cols
        ] + [sql.SQL("id = id")])
    )  # dynamically generate SET COL_NAME = %s, COL_NAME = %s,... etc.

    # the actual values of the changed columns in df
    cur.execute(q, relevant_values + [cur_id])  # set the relevant columns in the row with id = ID 
    print("ran query!")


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

def get_original_row(cur_id, original_db_df):

    # Usage inside your function:
    original_row = original_db_df.loc[original_db_df['id'] == cur_id]

    if original_row.empty:
        raise IdNotFoundInTableError(f"id '{cur_id}' exists in Excel but not in the database table.")

    return original_row

# update based on df. every changed column is updated
def update_based_on_df(original_db_df, df, cur):

    print("This is the dataframe we are supposed to be updating based on:\n ", df)

    for _, row in df.iterrows():
        cur_id = row['id']
        print("cur_id = ", cur_id)

        # Usage inside your function:
        original_row = get_original_row(cur_id, original_db_df)
        
        (changed_cols, relevant_values) = get_what_column_value_pairs_are_updated(original_row, row, df.columns)
        # which column value pairs are UPDATED not RESURRECTED- previously (in) removed now coming back as same/diff value

        #check for each of the changed_cols if it is a double change and if so say fuck it.
        for c,v in zip(changed_cols, relevant_values):
            cur.execute(sql.SQL("select {col_name} from mytb where id = %s").format(col_name=sql.Identifier(c)) , (cur_id,))

            current_val_before_change = cur.fetchone()[0]
            original_val = original_row[c].values[0] #what if there is no orginal value and completely new FIX THIS b ug

            
            if v != current_val_before_change and v != original_val and current_val_before_change != original_val:
                raise DoubleChangeError(
                    f"""Double change detected for id={cur_id}, column={c}: 
                    original value='{original_val}', conflicting changes to '{v}' and '{current_val_before_change}'."""
                )


        if not changed_cols:
            continue

        run_query_update_row_db(cur, changed_cols, relevant_values, cur_id) #runs query to actual set the changed_cols to relevant_rows




# create row with just id filled in db
def create_new_rows_table_if_id_doesnt_exist(cur, ids):

    res = set()

    for id in ids:
        cur.execute("select 1 from mytb where id=%s", [id] )
        if cur.fetchone() == None: #if id doesnt exist in table...
            cur.execute("insert into mytb(id) values(%s)", [id])
            res.add(id)
    
    print(res)

    return res

    # can get all the ids and then check which ids arent there then insert.
    # but again performance isnt important so fuck it



def get_ids_getting_removed(cur, ids_in_excel, view_name):

    # cur.execute("select 91123333333333333333333333333333333333333333333333333333333333333333333333343543245342455555555553422 ")
    # cur.fetchall()
    cur.execute(sql.SQL("select id from {view} where not (id = any(%s) )").format(view=sql.Identifier(view_name) )  
    , (ids_in_excel,) )

    r = cur.fetchall()

    # cur.execute("select 91123333333333333333333333333333333333333333333333333333333333333333333333343543245342455555555553422 ")
    # cur.fetchall()

    print("r "  ,r)

    #returns all the ids in which not id is in ids_in_excel
    return list(map(lambda x : x[0], r))

def empty_cell(cur, col_name, id):
    cur.execute(sql.SQL("update mytb set {col} = '' where id = %s")
                    .format(col=sql.Identifier(col_name)), (id,) )   

#get ids getting removed , then loop through colomns and ids getting removed and empty cells 
# where id is getting removed and col name is col_name
# return set of all that were removed from table 
def remove_from_table_nonshared(cur, df, ids_in_excel, view_name):

    res = set()

    print(ids_in_excel, view_name)

    #T.B.C = id + removed column --> remove

    print("Is it shared??? ", is_shared_info(4 ,'booby', cur))

    # print(is_shared_info(7, 'b', cur) )

    #removed id + column --> remove
    for id in ids_getting_removed: 
        for col_name in df.columns: # loop through all
            if not (col_name == 'id') and not is_shared_info(id, col_name, cur ):
                print("should be getting removed" , id,col_name)
                res.add( (id, col_name) )
                empty_cell(cur, col_name, id)

    print("res after remove_from_table_nonshared: ", res)

    return res


def update_database_based_on_dataframe(original_db_df, cur, view_name, df):

    # # Extract columns
    # view_columns = get_view_columns(cur, 'my_viewsssssss')
    # excel_columns = set(df.columns)

    # print("ids: ", list(df['id']), 'over')

    # # why do we need views
    # # --> to generate the excels. the excels must be dynamic. they change based on the information of table
    # # example changed excel1 --> change information on table --> change excel2 based on that info by using view to gen it

    # ids_in_view_based_on_excel =  list(df['id']) #get the ids based on id column of excel

    # gonna change the information based on the excel.
    # update table set col1=val1, col2=val2 etc. etc. for each value(dont even need change)
    update_based_on_df(original_db_df, df, cur)


def read_excel_with_errors(excel_file_name, sheet_name, dtype):

    try:
        return pd.read_excel(excel_file_name, sheet_name=sheet_name, dtype=dtype)
    
    except FileNotFoundError:
        raise SheetNotFoundError(f"Excel file '{excel_file_name}' not found.")
    except ValueError as e:
        if "Worksheet named" in str(e):
            raise SheetNotFoundError(f"Sheet '{sheet_name}' not found.")
        else:
            raise InvalidExcelFormatError("Excel format invalid or corrupted.")
    except Exception as e:
        raise InvalidExcelFormatError(f"Could not read Excel file: {e}")


def update_database_based_on_excel_one_view(original_db_df, cur, view_name, file_name):

    excel_file_name =  file_name_to_excel_file_name( file_name )  

    # Load the Excel file into a DataFrame
    df = reformat_df(
        read_excel_with_errors(excel_file_name, sheet_name=view_name, dtype=str)
    )

    validate_excel_legal(df)

    validate_view_matches_sheet_perfectly(cur, view_name, df)
    
    # view_columns = get_view_columns(cur, 'view1')


    #MORE VALIDATION. MAKE SURE MATCHING COLS AND IDS

    update_database_based_on_dataframe(original_db_df, cur, view_name,  df)

 


def update_database_based_on_all_excels(original_db_df, cur, view_infos):


    for view_name, file_name in view_infos:

        # print(view_name)
        update_database_based_on_excel_one_view(original_db_df, cur, view_name, file_name)

def update_database_inner(cur):
    cur.execute("select * from mytb") 
    original_db_df = get_view_from_db(cur, "mytb")
    print("original dataframe: \n", original_db_df)


    cur.execute("SELECT file_name FROM views;")
    file_names = set([row[0] for row in cur.fetchall()])  # extract from tuples

    validate_files(file_names)
    validate_sheets(cur, file_names)  

    view_infos =  get_all_views_from_views_table(cur)
    update_database_based_on_all_excels(original_db_df, cur, view_infos)

    # cur.execute("select * from mytb")
    # print( pd.DataFrame(cur.fetchall(), columns= [desc[0] for desc in cur.description]) )

    dump_all_views_and_table(cur, view_infos)

def update_database():
    execute_func_that_accesses_db( update_database_inner )


# update_database()