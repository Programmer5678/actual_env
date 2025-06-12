from fastapi import status
import pytest
import subprocess

from legal_excel import does_dir_contain_files_as_expected

# def test_update_db(client):
#     assert client.put("/update_db").status_code == status.HTTP_204_NO_CONTENT


# def test_created_view(cursor_with_all_views):
#     cursor_with_all_views.execute("select * from views")
#     print(cursor_with_all_views.fetchall())
#     cursor_with_all_views.execute("select * from view1")
#     print(cursor_with_all_views.fetchall())
#     cursor_with_all_views.execute("select * from view2")
#     print(cursor_with_all_views.fetchall())
#     cursor_with_all_views.execute("select * from view3")
#     print(cursor_with_all_views.fetchall())
#     cursor_with_all_views.execute("select * from view4")
#     print(cursor_with_all_views.fetchall())

# def test_view1_df( view1_df ):
#     print("view1_df:\n", view1_df)

# def test_read_juan_file( created_excel_file_path_file1 ):
#     subprocess.run(["python", "myprint.py", created_excel_file_path_file1], check=True)


# def test_read_files(created_excel_file_path_file1, created_excel_file_path_file2, created_excel_file_path_file3):
#     subprocess.run(["python", "myprint.py", created_excel_file_path_file1], check=True)
#     subprocess.run(["python", "myprint.py", created_excel_file_path_file2], check=True)
#     subprocess.run(["python", "myprint.py", created_excel_file_path_file3], check=True)

def test_read_files_v2(created_perfect_excel_files):
    subprocess.run(["python", "myprint.py", "file_version_dir_tests/file1.xlsx"], check=True)
    subprocess.run(["python", "myprint.py", "file_version_dir_tests/file2.xlsx"], check=True)
    subprocess.run(["python", "myprint.py", "file_version_dir_tests/file3.xlsx"], check=True)


# def test_created_mytb_excel_file(cursor, created_mytb_excel_file):
#     subprocess.run(["python", "myprint.py", "file_version_dir_tests/mytb.xlsx"], check=True)






# def test_perfect_files(client, cursor_with_all_views, created_perfect_excel_files, file_version_dir_tests):

#     print("created_perfect_excel_files: ", created_perfect_excel_files)

#     # pd.read_excel(created_perfect_excel_files[0], sheet_name="view1", dtype=dtype)
#     # pd.read_excel(created_perfect_excel_files[0], sheet_name="view2", dtype=dtype)
#     # pd.read_excel(created_perfect_excel_files[0], sheet_name="view3", dtype=dtype)
#     # pd.read_excel(created_perfect_excel_files[0], sheet_name="view4", dtype=dtype)

#     # make sure all the views and excel_files are what we want them to be at end
#     # so make sure created_perfect_excel_files do not change in essence(order is OK!)
#     # so basically matching the view*_df fixtures.
#     # make sure views match all the df fixtures. 

#     assert does_dir_contain_files_as_expected(created_perfect_excel_files, file_version_dir_tests)

#     response = client.put("/update_db")
#     if response.status_code !=  status.HTTP_204_NO_CONTENT:
#         print(response.json())
#     assert response.status_code == status.HTTP_204_NO_CONTENT


# def test_created_table(cursor_with_created_mytb):
#     cursor_with_created_mytb.execute("""
#         SELECT
#             column_name,
#             data_type,
#             character_maximum_length,
#             is_nullable,
#             column_default
#         FROM
#             information_schema.columns
#         WHERE
#             table_name = 'mytb';
#     """)
#     print(cursor_with_created_mytb.fetchall())

#     cursor_with_created_mytb.execute("SELECT * FROM mytb;")
#     print(cursor_with_created_mytb.fetchall())




# @pytest.mark.parametrize("payload", [ 
#     ([{
#         "ids" : [7, 70, 5, 1, 3, 100],
#         "view_name" : "view1"
#     }])
    
#     ])
# def test_change_ids(client, payload):
#     response = client.put("/change_ids" , json=payload )
#     assert response.status_code == status.HTTP_200_OK
    

# @pytest.mark.parametrize("payload", [ 
#     ([{
#         "ids" : [90],
#         "view_name" : "view1"
#     }])
    
#     ])
# def test_add_idss(client, payload):
#     response = client.post("/add_ids", json=payload)
#     # print(response.json())
#     assert response.status_code == status.HTTP_200_OK


# @pytest.mark.parametrize("payload", [ 
#     ([{
#         "ids" : [7, 70, 5, 1, 3, 100, 7, 70, 5, 1, 3, 100],
#         "view_name" : "view1"
#     }])
    
#     ])
# def test_change_ids_allow_dups_in_input(client, payload):
#     response = client.put("/change_ids_allow_dups_in_input", json=payload)
#     assert response.status_code == status.HTTP_200_OK


# @pytest.mark.parametrize("payload", [ 
#     ([{
#         "ids" : [90, 90,90,90, 70],
#         "view_name" : "view1"
#     }])
    
#     ])
# def test_add_ids_allow_dups_in_input(client, payload):
#     response = client.put("/add_ids_allow_dups_in_input", json=payload)
#     assert response.status_code == status.HTTP_200_OK


# @pytest.mark.parametrize("payload", [ 
#     ([{
#         "ids" : [90, 100],
#         "view_name" : "view1"
#     }])
    
#     ])
# def test_remove_ids(client, payload):
#     response = client.put("/remove_ids", json=payload)
#     assert response.status_code == status.HTTP_200_OK