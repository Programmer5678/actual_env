# api/routes/ids.py
from fastapi import APIRouter, status, Depends
from typing import List
from api import dependencies
from api.models.schemas import ChangeColsResponse, UpdateColsSheet, UpdateIdsSheet, ChangeIdsResponse
from backend.db.db_lifecycle import execute_func_that_accesses_db
from backend.services.handle_update_ids_requests import (
    change_ids_in_excel,
    add_ids_in_excel,
    remove_ids_in_excel,
    change_ids_in_excel_allow_dups_in_input,
    add_ids_in_excel_allow_dups_in_input,
)

from api.dependencies import get_dependencies, Dependencies

router = APIRouter(prefix="", tags=["ID Operations"])



# Helper function to create an API route handler for different ID update operations
def create_id_route_handler(operation_func, method: str, path: str):

    # Define a FastAPI route with the given path/method, and response model
    @router.api_route(path, methods=[method], response_model=ChangeIdsResponse)
    def handler(
        what_to_change: List[UpdateIdsSheet],  # input list of ChangeIdSheet(ids to change + sheet) from request body
        dependencies: Dependencies = Depends(get_dependencies)  # injected dependencies
    ):
        # Call the main processing function with input data + dependencies
        return operation_func(dependencies, what_to_change)

    return handler


# Create and register different routes by supplying the right operation function + HTTP method + path
change_ids_route = create_id_route_handler(change_ids_in_excel, "PUT", "/change_ids")

add_ids_route = create_id_route_handler(add_ids_in_excel, "POST", "/add_ids")

remove_ids_route = create_id_route_handler(remove_ids_in_excel, "PUT", "/remove_ids")

change_ids_allow_dups_route = create_id_route_handler(
    change_ids_in_excel_allow_dups_in_input, "PUT", "/change_ids_allow_dups_in_input"
)

add_ids_allow_dups_route = create_id_route_handler(
    add_ids_in_excel_allow_dups_in_input, "PUT", "/add_ids_allow_dups_in_input"
)






