
def compare_dataframes_sorted(df1, df2):
    
    df1_sorted = df1.sort_values(by='id').reset_index(drop=True)
    df2_sorted = df2.sort_values(by='id').reset_index(drop=True)

    return df1_sorted.equals(df2_sorted.reset_index(drop=True))