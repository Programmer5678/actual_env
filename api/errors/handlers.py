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
        return JSONResponse(status_code=424, content={"detail": f"The required Excel sheet was not found. SheetNotFoundError domain error message: {str(exc)}"})

    @app.exception_handler(InvalidExcelFormatError)
    def invalid_excel_format_handler(request: Request, exc: InvalidExcelFormatError):
        return JSONResponse(status_code=424, content={"detail": f"The Excel file format is invalid or corrupted. InvalidExcelFormatError domain error message: {str(exc)}"})

    @app.exception_handler(ExcelValidationError)
    def excel_validation_error_handler(request: Request, exc: ExcelValidationError):
        return JSONResponse(status_code=424, content={"detail": f"{str(exc)}. ExcelValidationError domain error message: {str(exc)}"})

    @app.exception_handler(InvalidIdColumnError)
    def invalid_id_column_handler(request: Request, exc: InvalidIdColumnError):
        return JSONResponse(status_code=424, content={"detail": f"The 'id' column contains non-integer or invalid values. InvalidIdColumnError domain error message: {str(exc)}"})

    @app.exception_handler(IdNotFoundInTableError)
    def id_not_found_in_table_handler(request: Request, exc: IdNotFoundInTableError):
        return JSONResponse(status_code=424, content={"detail": f"One or more IDs from the Excel file do not exist in the database. IdNotFoundInTableError domain error message: {str(exc)}"})

    @app.exception_handler(DoubleChangeError)
    def double_change_error_handler(request: Request, exc: DoubleChangeError):
        return JSONResponse(status_code=409, content={"detail": f"Inconsistent multiple changes detected in the same Excel cell. DoubleChangeError domain error message: {str(exc)}"})

    @app.exception_handler(DuplicateIdsInInputError)
    def duplicate_ids_error_handler(request: Request, exc: DuplicateIdsInInputError):
        return JSONResponse(status_code=422, content={"detail": f"Duplicate IDs found in the Excel input. DuplicateIdsInInputError domain error message: {str(exc)}"})

    @app.exception_handler(SheetViewMismatchError)
    def sheet_view_mismatch_handler(request: Request, exc: SheetViewMismatchError):
        return JSONResponse(status_code=424, content={"detail": f"Mismatch between Excel sheets and database views. SheetViewMismatchError domain error message: {str(exc)}"})

    @app.exception_handler(FileMismatchError)
    def file_mismatch_error_handler(request: Request, exc: FileMismatchError):
        return JSONResponse(status_code=424, content={"detail": f"Mismatch between files in directory and files in the views table. FileMismatchError domain error message: {str(exc)}"})

    @app.exception_handler(IdMismatchError)
    def id_mismatch_error_handler(request: Request, exc: IdMismatchError):
        return JSONResponse(status_code=424, content={"detail": f"The IDs in the Excel file do not match the database view. IdMismatchError domain error message: {str(exc)}"})

    @app.exception_handler(ColumnMismatchError)
    def column_mismatch_error_handler(request: Request, exc: ColumnMismatchError):
        return JSONResponse(status_code=424, content={"detail": f"The column names in Excel do not match the database view. ColumnMismatchError domain error message: {str(exc)}"})

    @app.exception_handler(EmptyRowError)
    def empty_row_handler(request: Request, exc: EmptyRowError):
        return JSONResponse(status_code=424, content={"detail": f"An Excel row is completely empty. EmptyRowError domain error message: {str(exc)}"})

    @app.exception_handler(EmptyColumnError)
    def empty_column_handler(request: Request, exc: EmptyColumnError):
        return JSONResponse(status_code=424, content={"detail": f"An Excel column is empty or unnamed. EmptyColumnError domain error message: {str(exc)}"})

    @app.exception_handler(InvalidColumnOrderError)
    def invalid_column_order_handler(request: Request, exc: InvalidColumnOrderError):
        return JSONResponse(status_code=424, content={"detail": f"The first column in the Excel file must be 'id'. InvalidColumnOrderError domain error message: {str(exc)}"})
