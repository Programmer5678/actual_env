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

@router.put("/change_ids")
def change_ids(what_to_change: List[ChangeIdsSheet], file_version_dir = Depends(get_file_version_dir)):
    changes_str = execute_func_that_accesses_db(lambda cur: change_ids_in_excel(cur, [obj.dict() for obj in what_to_change]), file_version_dir )
    return {"detail": changes_str}

@router.post("/add_ids")
def add_ids(what_to_add: List[ChangeIdsSheet], file_version_dir = Depends(get_file_version_dir)):
    changes_str = execute_func_that_accesses_db(lambda cur: add_ids_in_excel(cur, [obj.dict() for obj in what_to_add], file_version_dir))
    return {"detail": changes_str}

@router.put("/remove_ids")
def remove_ids(what_to_remove: List[ChangeIdsSheet], file_version_dir = Depends(get_file_version_dir)):
    changes_str = execute_func_that_accesses_db(lambda cur: remove_ids_in_excel(cur, [obj.dict() for obj in what_to_remove], file_version_dir))
    return {"detail": changes_str}

@router.put("/change_ids_allow_dups_in_input")
def change_ids_dups(what_to_change: List[ChangeIdsSheet], file_version_dir = Depends(get_file_version_dir)):
    changes_str = execute_func_that_accesses_db(lambda cur: change_ids_in_excel_allow_dups_in_input(cur, [obj.dict() for obj in what_to_change], file_version_dir))
    return {"detail": changes_str}

@router.put("/add_ids_allow_dups_in_input")
def add_ids_dups(what_to_add: List[ChangeIdsSheet], file_version_dir = Depends(get_file_version_dir) ):
    changes_str = execute_func_that_accesses_db(lambda cur: add_ids_in_excel_allow_dups_in_input(cur, [obj.dict() for obj in what_to_add], file_version_dir))
    return {"detail": changes_str}
