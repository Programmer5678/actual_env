import pandas as pd

from backend.df.df_helpers import create_df_from_list_dicts

#to be called AFTER execute
def get_df_from_cursor(cur):

    rows = cur.fetchall() 
    cols = [desc[0] for desc in cur.description]

    df = create_df_from_list_dicts(rows, cols)

    # print("DEBUG\n", df)

    if 'id' in df.columns:
        df = df.astype({'id': 'int64'})
    return df 
    #make sure id is read as int64 not object. pd.DataFrame doesnt infer this if there are no rows 

def get_file_names_from_db(cur):
    cur.execute( "select file_name from views" )
    file_names = set( list(el.values())[0] for el in cur.fetchall() )

    return file_names

def get_file_names_matching_views(cur, l_views):
    cur.execute(
        "SELECT file_name FROM views WHERE name = ANY(%s)",
        (l_views,)
    )

    return set ( r["file_name"] for r in cur.fetchall() )