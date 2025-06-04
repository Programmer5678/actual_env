# api/errors/handlers.py

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from domain_errors import *

def register_exception_handlers(app: FastAPI):
    @app.exception_handler(Exception)
    async def all_exception_handler(request: Request, exc: Exception):
        return JSONResponse(status_code=500, content={"detail": "Internal server error"})

    @app.exception_handler(SheetNotFoundError)
    async def sheet_not_found_handler(request: Request, exc: SheetNotFoundError):
        return JSONResponse(status_code=424, content={"detail": "The required Excel sheet was not found."})

    @app.exception_handler(InvalidExcelFormatError)
    async def invalid_excel_format_handler(request: Request, exc: InvalidExcelFormatError):
        return JSONResponse(status_code=424, content={"detail": "The Excel file format is invalid or corrupted."})

    @app.exception_handler(ExcelValidationError)
    async def excel_validation_error_handler(request: Request, exc: ExcelValidationError):
        return JSONResponse(status_code=424, content={"detail": str(exc)})

    @app.exception_handler(InvalidIdColumnError)
    async def invalid_id_column_handler(request: Request, exc: InvalidIdColumnError):
        return JSONResponse(status_code=424, content={"detail": "The 'id' column contains non-integer or invalid values."})

    @app.exception_handler(IdNotFoundInTableError)
    async def id_not_found_in_table_handler(request: Request, exc: IdNotFoundInTableError):
        return JSONResponse(status_code=424, content={"detail": "One or more IDs from the Excel file do not exist in the database."})

    @app.exception_handler(DoubleChangeError)
    async def double_change_error_handler(request: Request, exc: DoubleChangeError):
        return JSONResponse(status_code=409, content={"detail": "Inconsistent multiple changes detected in the same Excel cell."})

    @app.exception_handler(DuplicateIdsError)
    async def duplicate_ids_error_handler(request: Request, exc: DuplicateIdsError):
        return JSONResponse(status_code=424, content={"detail": "Duplicate IDs found in the Excel input."})

    @app.exception_handler(SheetViewMismatchError)
    async def sheet_view_mismatch_handler(request: Request, exc: SheetViewMismatchError):
        return JSONResponse(status_code=424, content={"detail": "Mismatch between Excel sheets and database views."})

    @app.exception_handler(FileMismatchError)
    async def file_mismatch_error_handler(request: Request, exc: FileMismatchError):
        return JSONResponse(status_code=424, content={"detail": "Mismatch between files in directory and files in the views table."})

    @app.exception_handler(IdMismatchError)
    async def id_mismatch_error_handler(request: Request, exc: IdMismatchError):
        return JSONResponse(status_code=424, content={"detail": "The IDs in the Excel file do not match the database view."})

    @app.exception_handler(ColumnMismatchError)
    async def column_mismatch_error_handler(request: Request, exc: ColumnMismatchError):
        return JSONResponse(status_code=424, content={"detail": "The column names in Excel do not match the database view."})
