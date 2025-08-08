#get the view names matching file_name from db
from raw_to_sql_safe_str import decode_sql_safe


def get_view_names_of_file_from_views_table(cur, file_name):
    cur.execute("select name from views where file_name = %s", (file_name,))
    return [x[0] for x in list(cur.fetchall())]


#decode to get the expected sheet names
def get_expected_sheets_of_file(cur, file_name):
    encoded_sheets = get_view_names_of_file_from_views_table(cur, file_name) 
    decoded_sheets = [ decode_sql_safe(s) for s in encoded_sheets ]

    return decoded_sheets