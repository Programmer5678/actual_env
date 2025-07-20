from fastapi import APIRouter, Depends
from api.dependencies import get_dependencies
from backend.view_helpers import get_all_views_from_views_table


router = APIRouter(tags=["Get all views"])

@router.get("/get_all_views")
def get_all_views( dependencies = Depends(get_dependencies) ):
    # return ["joe", "biden", "mcdonald"]
    return [ view_info.__dict__ for view_info in get_all_views_from_views_table(dependencies) ]