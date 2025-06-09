from fastapi import status
import pytest

# def test_update_db(client):
#     assert client.put("/update_db").status_code == status.HTTP_204_NO_CONTENT


def test_read_file(created_excel_file_path):
    import subprocess
    subprocess.run(["python", "myprint.py", created_excel_file_path], check=True)
    pass
        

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