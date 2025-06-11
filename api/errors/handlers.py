# api/errors/handlers.py

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from domain_errors import *

def register_exception_handlers(app: FastAPI):
    @app.exception_handler(Exception)
    def all_exception_handler(request: Request, exc: Exception):
        return JSONResponse(status_code=500, content={"detail": "Internal server error"})

    @app.exception_handler(SheetNotFoundError)
    def sheet_not_found_handler(request: Request, exc: SheetNotFoundError):
        return JSONResponse(status_code=424, content={"detail": "The required Excel sheet was not found."})

    @app.exception_handler(InvalidExcelFormatError)
    def invalid_excel_format_handler(request: Request, exc: InvalidExcelFormatError):
        return JSONResponse(status_code=424, content={"detail": "The Excel file format is invalid or corrupted."})

    @app.exception_handler(ExcelValidationError)
    def excel_validation_error_handler(request: Request, exc: ExcelValidationError):
        return JSONResponse(status_code=424, content={"detail": str(exc)})

    @app.exception_handler(InvalidIdColumnError)
    def invalid_id_column_handler(request: Request, exc: InvalidIdColumnError):
        return JSONResponse(status_code=424, content={"detail": "The 'id' column contains non-integer or invalid values."})

    @app.exception_handler(IdNotFoundInTableError)
    def id_not_found_in_table_handler(request: Request, exc: IdNotFoundInTableError):
        return JSONResponse(status_code=424, content={"detail": "One or more IDs from the Excel file do not exist in the database."})

    @app.exception_handler(DoubleChangeError)
    def double_change_error_handler(request: Request, exc: DoubleChangeError):
        return JSONResponse(status_code=409, content={"detail": "Inconsistent multiple changes detected in the same Excel cell."})

    @app.exception_handler(DuplicateIdsInInputError)
    def duplicate_ids_error_handler(request: Request, exc: DuplicateIdsInInputError):
        return JSONResponse(status_code=422, content={"detail": "Duplicate IDs found in the Excel input."})

    @app.exception_handler(SheetViewMismatchError)
    def sheet_view_mismatch_handler(request: Request, exc: SheetViewMismatchError):
        return JSONResponse(status_code=424, content={"detail": "Mismatch between Excel sheets and database views."})

    @app.exception_handler(FileMismatchError)
    def file_mismatch_error_handler(request: Request, exc: FileMismatchError):
        return JSONResponse(status_code=424, content={"detail": "Mismatch between files in directory and files in the views table."})

    @app.exception_handler(IdMismatchError)
    def id_mismatch_error_handler(request: Request, exc: IdMismatchError):
        return JSONResponse(status_code=424, content={"detail": "The IDs in the Excel file do not match the database view."})

    @app.exception_handler(ColumnMismatchError)
    def column_mismatch_error_handler(request: Request, exc: ColumnMismatchError):
        return JSONResponse(status_code=424, content={"detail": "The column names in Excel do not match the database view."})

    @app.exception_handler(EmptyRowError)
    def empty_row_handler(request: Request, exc: EmptyRowError):
        return JSONResponse(status_code=422, content={"detail": "An Excel row is completely empty."})

    @app.exception_handler(EmptyColumnError)
    def empty_column_handler(request: Request, exc: EmptyColumnError):
        return JSONResponse(status_code=422, content={"detail": "An Excel column is empty or unnamed."})

    @app.exception_handler(InvalidColumnOrderError)
    def invalid_column_order_handler(request: Request, exc: InvalidColumnOrderError):
        return JSONResponse(status_code=422, content={"detail": "The first column in the Excel file must be 'id'."})
