
import pandas as pd
from domain_errors import *

def replace_nan_with_empty(dataframe):
    return dataframe.map(lambda x : '' if pd.isna(x) else x)  # update df ---> now '' as empty not NaN

def reformat_spaces_string(s): 
    # convert whitespaces to single space for consistent formatting, and of course remove from start and end
    return " ".join(filter(lambda x : x != '', str(s).split()))  # split => get array of words and empty strings
    # => filter remove the empty strings, join => convert the array of words to string

# reformat all spaces in df
def reformat_spaces_df(dataframe):
    x = dataframe.map(reformat_spaces_string)
    x.columns = x.columns.map(reformat_spaces_string)
    return x

# convert column callled id to integer column. 
# Very important for sql queries as well see later
def convert_id_column_to_int(df):

    # print("df['id']: ", df['id'])

    try:
        df['id'] = pd.to_numeric(df['id'], errors='raise').astype('int64')
        return df
    except Exception as e:
        raise InvalidIdColumnError(f"Failed to convert 'id' column to int: {e}")

# inplace convert datatype of columns to string
def convert_column_names_to_str(df):
    df.columns.map(str)
    return df

def reformat_df(dataframe):
    return convert_id_column_to_int(reformat_spaces_df(replace_nan_with_empty(
        convert_column_names_to_str(dataframe))))
