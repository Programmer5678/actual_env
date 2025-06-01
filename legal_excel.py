def reformat_spaces_string(s): 
#convert whitespaces to single space for consistent formatting, and of course remove from start and end
    return " ".join( filter(lambda x : x != '', s.split() ) ) #split => get array of words and empty strings
    # => filter remove the empty strings, join => convert the array of words to string

def validate_excel_legal(df):

    # If any row contains just NaN or ''(all == True), raise exception
    if ((df == '') | df.isna()).all(axis=1).any():
        raise Exception("no empty rows allowed here")

    # If any column is empty, it is named 'Unnamed: [column index]'
    for colName in df.columns:
        if "Unnamed: " in colName:
            raise Exception("no empty columns allowed here")

    # First column should be id!
    if df.columns[0] != 'id':
        raise Exception(f"first column should be id not {df.columns[0]}")
