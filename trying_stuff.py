from handle_views import create_view, create_empty_view
from db_lifecycle import finish_db, open_db
from view_info import ViewInfo

# (conn, cur) = open_db("cdb")
# vi = ViewInfo("ericson")
# vi.file_name = "maccabi"
# vi.ids = [1,2,3,4]
# vi.col_names = ["id", "col11", "col13"]
# create_view(cur, vi )
# conn.commit()
# finish_db(conn, cur)


import pandas as pd
cols = [ ('col' + str(i) ) for i in range(1,9) ]
ids = [ ('id' + str(i) ) for i in range(1,9) ]
sample_mytb_df_data = [ [id_num] + [ cols[col_num-1] + ids[id_num-1] for col_num in range(1,9) ] for id_num in range(1,9) ]
sample_mytb_df_data[3] [4] = ''
sample_mytb_df_columns = ['id'] + cols  
sample_mytb_df = pd.DataFrame(sample_mytb_df_data, columns = sample_mytb_df_columns)

print(df)