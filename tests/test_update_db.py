from fastapi import status
import pytest
import subprocess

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


# def test_read_files(created_excel_file_path_file1, created_excel_file_path_file2, created_excel_file_path_file3):
#     subprocess.run(["python", "myprint.py", created_excel_file_path_file1], check=True)
#     subprocess.run(["python", "myprint.py", created_excel_file_path_file2], check=True)
#     subprocess.run(["python", "myprint.py", created_excel_file_path_file3], check=True)

# def test_read_files_v2(created_perfect_excel_files):
#     subprocess.run(["python", "myprint.py", "file_version_dir_tests/file1.xlsx"], check=True)
#     subprocess.run(["python", "myprint.py", "file_version_dir_tests/file2.xlsx"], check=True)
#     subprocess.run(["python", "myprint.py", "file_version_dir_tests/file3.xlsx"], check=True)


def test_perfect_files(client, cursor_with_all_views, created_perfect_excel_files):
    assert client.put("/update_db").status_code == status.HTTP_204_NO_CONTENT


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