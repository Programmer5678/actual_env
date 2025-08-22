from fastapi import APIRouter, Depends, status
from api.dependencies import Dependencies, get_dependencies
from api.models.schemas import NewTable


router = APIRouter(prefix="", tags=["New Table"])

# change the cols...
@router.post("/new_table", status_code=status.HTTP_204_NO_CONTENT )
def new_table(
    new_table: NewTable,
    dependencies: Dependencies = Depends(get_dependencies)  # injected dependencies
):
    pass