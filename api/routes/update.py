# api/routes/update.py

from fastapi import APIRouter, status, Depends
from excel_to_json import update_database
from get_file_version_dir import get_file_version_dir


router = APIRouter(tags=["Update"])


@router.put("/update_db", status_code=status.HTTP_204_NO_CONTENT )
def update_db( file_version_dir = Depends(get_file_version_dir) ):
# def update_db():
    update_database( file_version_dir )
    return
