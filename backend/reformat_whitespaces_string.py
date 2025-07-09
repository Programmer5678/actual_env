def reformat_whitespaces_string(s): 

    # string with only spaces is converted to empty string!

    # convert whitespaces to single space for consistent formatting, and of course remove from start and end
    return " ".join(filter(lambda x : x != '', str(s).split()))  # split => get array of words and empty strings
    # => filter remove the empty strings, join => convert the array of words to string