from fastapi import APIRouter, Depends
from api.dependencies import Dependencies, get_dependencies
from api.models.schemas import ChangeColsResponse, UpdateColsSheet
from backend.services.change_view_columns import change_cols_in_excel


router = APIRouter(prefix="", tags=["Col Operations"])

# change the cols...
@router.put("/change_cols", response_model=ChangeColsResponse)
def change_cols(
    what_to_change: UpdateColsSheet,
    dependencies: Dependencies = Depends(get_dependencies)  # injected dependencies
):
    return change_cols_in_excel(what_to_change, dependencies)