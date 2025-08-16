import pandas as pd

#to be called AFTER execute
def get_df_from_cursor(cur):
    df = pd.DataFrame(cur.fetchall(), columns=[desc[0] for desc in cur.description])

    # print("DEBUG\n", df)

    if 'id' in df.columns:
        df = df.astype({'id': 'int64'})
    return df 
    #make sure id is read as int64 not object. pd.DataFrame doesnt infer this if there are no rows 

