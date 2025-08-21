import pandas as pd

#to be called AFTER execute
def get_df_from_cursor(cur):
    df = pd.DataFrame(cur.fetchall(), columns=[desc[0] for desc in cur.description])

    # print("DEBUG\n", df)

    if 'id' in df.columns:
        df = df.astype({'id': 'int64'})
    return df 
    #make sure id is read as int64 not object. pd.DataFrame doesnt infer this if there are no rows 

def get_file_names_from_db(cur):
    cur.execute( "select file_name from views" )
    file_names = set( el[0] for el in cur.fetchall() )

    return file_names

def get_file_names_matching_views(cur, l_views):
    cur.execute(
        "SELECT file_name FROM views WHERE name = ANY(%s)",
        (l_views,)
    )

    return set ( r.file_name for r in cur.fetchall() )