# api/routes/update.py

from fastapi import APIRouter, status
from excel_to_json import update_database

router = APIRouter(tags=["Update"])

@router.put("/update_db", status_code=status.HTTP_204_NO_CONTENT)
def update_db():
    update_database()
    return
