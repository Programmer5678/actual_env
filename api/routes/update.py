# api/routes/update.py

from fastapi import APIRouter, status, Depends
from backend.services.update_database_request import update_database
from api.dependencies import get_dependencies, Dependencies

router = APIRouter(tags=["Update"])

@router.put("/update_db", status_code=status.HTTP_204_NO_CONTENT )
def update_db( dependencies = Depends(get_dependencies) ):
    update_database( dependencies )
    return

# @router.put("/update_db", status_code=status.HTTP_204_NO_CONTENT )
# def update_db( dependencies  : Dependencies = Depends(get_dependencies) ):
#     update_database( dependencies )
#     return
