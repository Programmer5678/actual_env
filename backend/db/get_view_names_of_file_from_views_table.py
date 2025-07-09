def get_view_names_of_file_from_views_table(cur, file_name):
    cur.execute("select name from views where file_name = %s", (file_name,))
    return [x[0] for x in list(cur.fetchall())]