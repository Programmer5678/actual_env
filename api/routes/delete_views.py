from fastapi import APIRouter, Depends, status
from api.dependencies import Dependencies, get_dependencies
from api.models.schemas import DeleteViews

from backend.services.delete_views_service import delete_views_service


router = APIRouter(prefix="", tags=["Delete Views"])

# change the cols...
@router.delete("/delete_views", status_code=status.HTTP_204_NO_CONTENT )
def delete_views(
    delete_views: DeleteViews,
    dependencies: Dependencies = Depends(get_dependencies)  # injected dependencies
):
    delete_views_service(delete_views, dependencies)