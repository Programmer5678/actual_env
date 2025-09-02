#get the view names matching file_name from db


def get_view_names_of_file_from_views_table(cur, file_name):
    cur.execute("select name from views where file_name = %s", (file_name,))
    return [list(x.values())[0] for x in list(cur.fetchall())]


# #decode to get the expected sheet names
# def get_expected_sheets_of_file(cur, file_name):
#     encoded_sheets = get_view_names_of_file_from_views_table(cur, file_name) 
#     decoded_sheets = [ decode_sql_safe(s) for s in encoded_sheets ]

#     return decoded_sheets

    