# api/routes/ids.py
from fastapi import APIRouter, status, Depends
from typing import List
from api.models.schemas import ChangeIdsSheet
from db_lifecycle import execute_func_that_accesses_db
from handle_ids import (
    change_ids_in_excel,
    add_ids_in_excel,
    remove_ids_in_excel,
    change_ids_in_excel_allow_dups_in_input,
    add_ids_in_excel_allow_dups_in_input,
)

from get_file_version_dir import get_file_version_dir

router = APIRouter(prefix="", tags=["ID Operations"])

def process_id_changes( what_to_change, file_version_dir, func):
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
    changes_str = execute_func_that_accesses_db(
        lambda cur: func(cur, [obj.dict() for obj in what_to_change], file_version_dir)
    )
    return {"detail": changes_str}


@router.put("/change_ids")
def change_ids(what_to_change: List[ChangeIdsSheet], file_version_dir=Depends(get_file_version_dir)):
    return process_id_changes(what_to_change, file_version_dir, change_ids_in_excel)


@router.post("/add_ids")
def add_ids(what_to_change: List[ChangeIdsSheet], file_version_dir=Depends(get_file_version_dir)):
    return process_id_changes(what_to_change, file_version_dir, add_ids_in_excel)


@router.put("/remove_ids")
def remove_ids(what_to_change: List[ChangeIdsSheet], file_version_dir=Depends(get_file_version_dir)):
    return process_id_changes( what_to_change, file_version_dir, remove_ids_in_excel)


@router.put("/change_ids_allow_dups_in_input")
def change_ids_dups(what_to_change: List[ChangeIdsSheet], file_version_dir=Depends(get_file_version_dir)):
    return process_id_changes(what_to_change, file_version_dir, change_ids_in_excel_allow_dups_in_input)


@router.put("/add_ids_allow_dups_in_input")
def add_ids_dups(what_to_change: List[ChangeIdsSheet], file_version_dir=Depends(get_file_version_dir)):
    return process_id_changes(what_to_change, file_version_dir, add_ids_in_excel_allow_dups_in_input)
