
import pandas as pd
from domain_errors import *

def replace_nan_with_empty(dataframe):
    return dataframe.map(lambda x : '' if pd.isna(x) else x)  # update df ---> now '' as empty not NaN

def reformat_whitespaces_string(s): 

    # string with only spaces is converted to empty string!

    # convert whitespaces to single space for consistent formatting, and of course remove from start and end
    return " ".join(filter(lambda x : x != '', str(s).split()))  # split => get array of words and empty strings
    # => filter remove the empty strings, join => convert the array of words to string

# reformat all spaces in df
def reformat_whitespaces_df(dataframe):
    x = dataframe.map(reformat_whitespaces_string)
    x.columns = x.columns.map(reformat_whitespaces_string)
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


def remove_trailing_empty_rows(df):

    cur = df.copy()     

    while len(cur):  # while there are still rows
        # check if last row is all empty strings
        if (cur.iloc[-1] == "").all():
            # remove last row
            cur = cur.iloc[:-1]
            continue  # check next last row
        break  # last row is not empty, stop

    return cur  # return the cleaned DataFrame
        

def remove_trailing_whitespace_columns(df):
    # Get a list of all column names
    cols = list(df.columns)

    # Loop until there are no columns left or break early
    while len(cols):
        col_name = cols[-1]  # Take the last column name

        # Check two conditions:
        # 1) Column name is empty after trimming whitespace or contains "Unnamed"
        # 2) The entire column's data consists only of empty strings
        if (reformat_whitespaces_string(col_name) == "" or "Unnamed" in col_name) \
           and (df[col_name].astype(str) == "").all():
            cols.pop()  # Remove the last column from the list
        else:
            break  # Stop if last column does not meet removal criteria

    # Return the DataFrame with the filtered list of columns
    return df[cols]


def reformat_df(dataframe):

    return convert_id_column_to_int ( remove_trailing_whitespace_columns (remove_trailing_empty_rows ( reformat_whitespaces_df(replace_nan_with_empty(
        convert_column_names_to_str(dataframe))))))


     
