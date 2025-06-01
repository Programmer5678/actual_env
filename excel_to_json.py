import pandas as pd
import psycopg2
from psycopg2 import sql
from legal_excel import validate_excel_legal
from db_lifecycle import *
from handle_views import *
from reformat import *
from dump_views_to_excel import *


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


def get_what_column_value_pairs_are_updated(original_row, row, df_columns,removed ):

    cur_id = row['id']

    f = lambda col: (col != 'id' 
    and (original_row.empty or (row[col] != original_row[col].values[0])) #theses need update of course
    and (cur_id, col) not in removed ) 
    # but what about the ones with current empty value. as in deleted

    # col == 'id' --> irrelevant we don't need to set it.
    # if the col for that id doesn't exist (original_row.empty) then relevant.
    # if there is mismatch --> so need an update then relevant
    changed_cols = list(filter(f, df_columns))
    relevant_values = list(row.loc[changed_cols])

    return (changed_cols, relevant_values)


# update based on df. every changed column is updated
def update_based_on_df(original_db_df, df, cur, removed, which_ids_newly_created_table):

    print("This is the dataframe we are supposed to be updating based on:\n ", df)

    for _, row in df.iterrows():
        cur_id = row['id']
        print("cur_id = ", cur_id)
        original_row = original_db_df.loc[original_db_df['id'] == cur_id]  # get row from original_db_df with id = cur_id
        (changed_cols, relevant_values) = get_what_column_value_pairs_are_updated(original_row, row, df.columns, removed)
        # which column value pairs are UPDATED not RESURRECTED- previously (in) removed now coming back as same/diff value

        if cur_id not in which_ids_newly_created_table: #if id is newly created no need to check - its the first change anyways

            #check for each of the changed_cols if it is a double change and if so say fuck it.
            for c,v in zip(changed_cols, relevant_values):
                cur.execute(sql.SQL("select {col_name} from mytb where id = %s").format(col_name=sql.Identifier(c)) , (cur_id,))

                current_val_before_change = cur.fetchone()[0]

                #if there is an original_val it is ok to set to because a cell with original_val is not a real update
                #but otherwise and difference is disaster
                if (original_row.empty or c not in original_row.columns):
                    if( v != current_val_before_change) : 
                        raise Exception(f"""double new value! setting id= {cur_id}, column {c} to
                        both "{v}" and "{current_val_before_change}" """) 
                    break

                original_val = original_row[c].values[0] #what if there is no orginal value and completely new FIX THIS b ug 

                if v != current_val_before_change and v != original_val and current_val_before_change != original_val:
                    raise Exception(f"""double change! changing id= {cur_id}, column {c} from "{original_val}" to
                    both "{v}" and "{current_val_before_change}" """)

        resurrections = [x for x in removed if x[0] == cur_id and x[1] in df.columns ]   
        c2 = [ x[1] for x in resurrections ]
        r2 = list(row.loc[c2])

        removed = removed - set(resurrections)

        print(f"extra columns that should be resurrected for id {cur_id}: {c2}, values {r2}: ")
        # print('col11' in changed_cols)


        if not changed_cols:
            continue

        print("changed_cols: ", changed_cols, ", c2: ", c2, ", relevant_values: ", relevant_values, ", r2: ", r2)
        run_query_update_row_db(cur, changed_cols+c2, relevant_values+r2, cur_id) #runs query to actual set the changed_cols to relevant_rows

    print("removed by the end: ", removed)


    return removed


# create row with just id filled in db
def create_new_rows_table_if_id_doesnt_exist(cur, ids):

    res = set()

    for id in ids:
        cur.execute("select 1 from mytb where id=%s", [id] )
        if cur.fetchone() == None: #if id doesnt exist in table...
            cur.execute("insert into mytb(id) values(%s)", [id])
            res.add(id)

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
    ids_getting_removed = get_ids_getting_removed(cur, ids_in_excel, view_name)
    print("getting removed: ", ids_getting_removed)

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


def update_database_based_on_dataframe(original_db_df, cur, view_name, df, removed):
    # print("shared fr? ", is_shared_info(5, 'col13', cur))

    # Extract columns
    view_columns = get_view_columns(cur, 'my_view')
    excel_columns = set(df.columns)

    # Validate
    #validate_excel_superset(excel_columns, table_columns)

    # Create table
    # create_table(cur, 'mytb', df2.columns)


    print("ids: ", list(df['id']), 'over')

    # why do we need views
    # --> to generate the excels. the excels must be dynamic. they change based on the information of table
    # example changed excel1 --> change information on table --> change excel2 based on that info by using view to gen it

    ids_in_view_based_on_excel =  list(df['id']) #get the ids based on id column of excel
    
    # this is the set of all col_name , id pairs which were removed from the db completely
    # but they may return of course because other table now stored em 
    removed |= remove_from_table_nonshared(cur, df, ids_in_view_based_on_excel, view_name) #delete cells from mytb itself if they arent shared! Of course this is not an update
    # to track to make sure no 2 updates for cell. rather it is a delete...
    #T.B.C = remove completely row from table(table! not view!) if it is empty 

    print("removed after update_database_based_on_dataframe", removed)

    change_ids(cur, ids_in_view_based_on_excel , view_name) #update view - just the ids not the col_names

    #what if row with new id is in excel? then we have to insert into table.
    # just the id leave the rest balnk and fill it out with the rest of shit
    which_ids_newly_created_table = create_new_rows_table_if_id_doesnt_exist(cur, ids_in_view_based_on_excel)

    # gonna change the information based on the excel.
    # update table set col1=val1, col2=val2 etc. etc. for each value(dont even need change 
    # ---> just the values becuase performance is not a consideration. )
    removed = update_based_on_df(original_db_df, df, cur, removed, which_ids_newly_created_table)

    #for v in views: if view has the same (id, col_name) combo  --> then shared

    #other stuff. deleted rows are an issue. if a row is deleted, we must remove everything NOT SHARED - so view specific.
    # col_name(exampe score) and id is only part of this view for this --> clear it in table. 
    # otherwise --> do nothing except remove from view
    # anyways --> remove from view
    # new rows --> change view for more ids. 


    # views table
    # should be able to remove a row from a certain table(  )


    # view = select colname1, colname2 ,.... from table where id in (id1, id2 ....)
    # view = columns and ids 
    # modify view --> change the columns and ids AND change the view in sql table





    # update mytb
    #     set col11 = val11,
    #         col12 = val12,
    #         col13 = val13
    #     where id = ...


    # Next step:

    # simulate with views now. so we talking one view one excel. so we should already have stored which the correspondence of views 
    # and excel tables. but wait. that later.

    # lets say one view is just columns id col11 col12 col13. the other view is id col11 col 12 col14 col15.  
    # the excel is the data for the first view. 
    # viewnames: view1 and view2. again this is just a sim. 

    return removed



def update_database_based_on_excel_one_view(original_db_df, cur, view_name, file_name, removed):

    excel_file_name = file_name + ".xlsx"

    # Load the Excel file into a DataFrame
    df = reformat_df(pd.read_excel(excel_file_name, sheet_name=view_name, dtype=str))
    validate_excel_legal(df)

    removed = update_database_based_on_dataframe(original_db_df, cur, view_name,  df, removed)

    return removed


def update_database_based_on_excel(original_db_df, cur, view_infos):

    removed = set()

    for view_name, file_name in view_infos:
        # print(view_name)
        removed = update_database_based_on_excel_one_view(original_db_df, cur, view_name, file_name, removed)

    print("removed: ", removed)



(conn, cur) = open_db()

cur.execute("select * from mytb") 
original_db_df = get_view_from_db(cur, "mytb")
print("original dataframe: \n", original_db_df)

view_infos =  get_all_views_from_views_table(cur)
update_database_based_on_excel(original_db_df, cur, view_infos)

# s = "select col13 from mytb where id = 3"
# cur.execute(s)


# dump_all_views_and_table(cur, view_infos)


print("SUCCCCCCCCCCCCCCCCCCCCCCCEEEEEEEEEEEEEEEEEEESSSSSSSSSSSSSSSSSSSSSFUL FINISH")
cur.execute("select * from mytb")
print([desc[0] for desc in cur.description])
print(cur.fetchall())
# finish_db(conn, cur)

