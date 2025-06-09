# api/routes/ids.py
from fastapi import APIRouter, status, Depends
from typing import List
from api.models.schemas import ChangeIdsSheet, HandleIdsResponse
from db_lifecycle import execute_func_that_accesses_db
from handle_ids import (
    change_ids_in_excel,
    add_ids_in_excel,
    remove_ids_in_excel,
    change_ids_in_excel_allow_dups_in_input,
    add_ids_in_excel_allow_dups_in_input,
)

from api.dependencies import get_dependencies, Dependencies

router = APIRouter(prefix="", tags=["ID Operations"])

def process_id_changes( what_to_change, dependencies, func ):
    """
    General handler to apply changes to IDs in Excel files,
    calling the provided 'func' with a DB cursor, the list of changes,
    and the file version directory.

    Args:
        cur: Database cursor (or a context providing DB access).
        what_to_change: List of ChangeIdsSheet objects representing changes.
        file_version_dir: Directory path for file versioning.
        func: The specific function to call that performs the change operation.

    Returns:
        A dict with the details of the changes made (usually a status message).
    """
    # Convert ChangeIdsSheet objects to dictionaries for processing
    changes_str = func(dependencies, [obj.model_dump() for obj in what_to_change] )

    return {"detail": changes_str}


@router.put("/change_ids", response_model = HandleIdsResponse )
def change_ids(what_to_change: List[ChangeIdsSheet],  dependencies: Dependencies = Depends(get_dependencies) ):
    return process_id_changes(what_to_change , dependencies, change_ids_in_excel)


@router.post("/add_ids", response_model = HandleIdsResponse )
def add_ids(what_to_change: List[ChangeIdsSheet],  dependencies: Dependencies = Depends(get_dependencies) ):
    # print("say ma nam sassda")
    return process_id_changes(what_to_change, dependencies, add_ids_in_excel)


@router.put("/remove_ids", response_model = HandleIdsResponse )
def remove_ids(what_to_change: List[ChangeIdsSheet], dependencies: Dependencies = Depends(get_dependencies)):
    return process_id_changes( what_to_change, dependencies, remove_ids_in_excel)


@router.put("/change_ids_allow_dups_in_input", response_model = HandleIdsResponse )
def change_ids_dups(what_to_change: List[ChangeIdsSheet],  dependencies: Dependencies = Depends(get_dependencies)):
    return process_id_changes(what_to_change, dependencies, change_ids_in_excel_allow_dups_in_input)


@router.put("/add_ids_allow_dups_in_input", response_model = HandleIdsResponse )
def add_ids_dups(what_to_change: List[ChangeIdsSheet], dependencies: Dependencies = Depends(get_dependencies)):
    return process_id_changes(what_to_change, dependencies, add_ids_in_excel_allow_dups_in_input)

