# from fastapi import FastAPI, HTTPException, Body, status, Request
# from fastapi.responses import JSONResponse
# from pydantic import BaseModel
# from typing import List
# import psycopg2


# from db_lifecycle import execute_func_that_accesses_db
# from handle_views import get_ids_from_view
# from handle_ids import change_ids_in_excel, add_ids_in_excel, remove_ids_in_excel, add_ids_in_excel_allow_dups_in_input, change_ids_in_excel_allow_dups_in_input
# from excel_to_json import update_database

# from domain_errors import *

# app = FastAPI()

# @app.exception_handler(Exception)
# def all_exception_handler(request, exc: Exception):
#     # You should log the error here
#     return JSONResponse(
#         status_code=500,
#         content={"detail": "Internal server error"},
#     )

# @app.exception_handler(SheetNotFoundError)
# def sheet_not_found_handler(request: Request, exc: SheetNotFoundError):
#     return JSONResponse(
#         status_code=424,
#         content={"detail": "The required Excel sheet was not found."}
#     )

# @app.exception_handler(InvalidExcelFormatError)
# def invalid_excel_format_handler(request: Request, exc: InvalidExcelFormatError):
#     return JSONResponse(
#         status_code=424,
#         content={"detail": "The Excel file format is invalid or corrupted."}
#     )

# @app.exception_handler(ExcelValidationError)
# def excel_validation_error_handler(request: Request, exc: ExcelValidationError):
#     return JSONResponse(
#         status_code=424,
#         content={"detail": str(exc)}
#     )

# @app.exception_handler(InvalidIdColumnError)
# def invalid_id_column_handler(request: Request, exc: InvalidIdColumnError):
#     return JSONResponse(
#         status_code=424,
#         content={"detail": "The 'id' column contains non-integer or invalid values."}
#     )

# @app.exception_handler(IdNotFoundInTableError)
# def id_not_found_in_table_handler(request: Request, exc: IdNotFoundInTableError):
#     return JSONResponse(
#         status_code=424,
#         content={"detail": "One or more IDs from the Excel file do not exist in the database."}
#     )

# @app.exception_handler(DoubleChangeError)
# def double_change_error_handler(request: Request, exc: DoubleChangeError):
#     return JSONResponse(
#         status_code=409,
#         content={"detail": "Inconsistent multiple changes detected in the same Excel cell."}
#     )

# @app.exception_handler(DuplicateIdsError)
# def duplicate_ids_error_handler(request: Request, exc: DuplicateIdsError):
#     return JSONResponse(
#         status_code=424,
#         content={"detail": "Duplicate IDs found in the Excel input."}
#     )

# @app.exception_handler(SheetViewMismatchError)
# def sheet_view_mismatch_handler(request: Request, exc: SheetViewMismatchError):
#     return JSONResponse(
#         status_code=424,
#         content={"detail": "Mismatch between Excel sheets and database views."}
#     )

# @app.exception_handler(FileMismatchError)
# def file_mismatch_error_handler(request: Request, exc: FileMismatchError):
#     return JSONResponse(
#         status_code=424,
#         content={"detail": "Mismatch between files in directory and files in the views table."}
#     )

# @app.exception_handler(IdMismatchError)
# def id_mismatch_error_handler(request: Request, exc: IdMismatchError):
#     return JSONResponse(
#         status_code=424,
#         content={"detail": "The IDs in the Excel file do not match the database view."}
#     )

# @app.exception_handler(ColumnMismatchError)
# def column_mismatch_error_handler(request: Request, exc: ColumnMismatchError):
#     return JSONResponse(
#         status_code=424,
#         content={"detail": "The column names in Excel do not match the database view."}
#     )


# @app.put("/update_db",  status_code=status.HTTP_204_NO_CONTENT) #idempotent - use put
# def api_update_database():
#     update_database()
#     return 

# # ids, sheet_name

# from pydantic import BaseModel
# from typing import List, Optional

# class ChangeIdsSheet(BaseModel):
#     ids : List[int]
#     view_name : str
    

# @app.put("/change_ids" )
# def api_change_ids( what_to_change : List[ChangeIdsSheet] ):
#     changes_str = execute_func_that_accesses_db( lambda cur : change_ids_in_excel( cur ,[obj.dict() for obj in what_to_change] ) ) 

#     return { "detail" : changes_str }

# @app.post("/add_ids" )
# def api_change_ids( what_to_add : List[ChangeIdsSheet] ):
#     changes_str = execute_func_that_accesses_db( lambda cur : add_ids_in_excel( cur ,[obj.dict() for obj in what_to_add] ) ) 

#     return { "detail" : changes_str }

# @app.put("/remove_ids" )
# def api_change_ids( what_to_remove : List[ChangeIdsSheet] ):
#     changes_str = execute_func_that_accesses_db( lambda cur : remove_ids_in_excel( cur ,[obj.dict() for obj in what_to_remove] ) ) 

#     return { "detail" : changes_str }


# @app.put("/change_ids_allow_dups_in_input" )
# def api_change_ids( what_to_change : List[ChangeIdsSheet] ):
#     changes_str = execute_func_that_accesses_db( lambda cur : change_ids_in_excel_allow_dups_in_input( cur ,[obj.dict() for obj in what_to_change] ) ) 

#     return { "detail" : changes_str }

# @app.put("/add_ids_allow_dups_in_input" )
# def api_change_ids( what_to_add : List[ChangeIdsSheet] ):
#     changes_str = execute_func_that_accesses_db( lambda cur : add_ids_in_excel_allow_dups_in_input( cur ,[obj.dict() for obj in what_to_add] ) ) 

#     return { "detail" : changes_str }



