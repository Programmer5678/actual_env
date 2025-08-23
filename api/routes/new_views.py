import os
from fastapi import APIRouter, Depends, status
from api.dependencies import Dependencies, get_dependencies
from api.models.schemas import NewViews
from backend.services.new_views import create_new_views


router = APIRouter(prefix="", tags=["New View"])

# change the cols...
@router.post("/new_views", status_code=status.HTTP_204_NO_CONTENT )
def new_views(
    new_views: NewViews,
    dependencies: Dependencies = Depends(get_dependencies)  # injected dependencies
):
    create_new_views(new_views, dependencies)
    

