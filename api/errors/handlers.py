# api/errors/handlers.py

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from backend.domain_errors import *

def register_exception_handlers(app: FastAPI):
    
    @app.exception_handler(Exception)
    def all_exception_handler(request: Request, exc: Exception):
        return JSONResponse(
            status_code=500,
            content={
                "error": exc.__class__.__name__,
                "detail": "Internal server error"
            }
        )

    @app.exception_handler(SheetNotFoundError)
    def sheet_not_found_handler(request: Request, exc: SheetNotFoundError):
        return JSONResponse(
            status_code=424,
            content={
                "error": exc.__class__.__name__,
                "detail": f"The required Excel sheet was not found. {str(exc)}"
            }
        )

    @app.exception_handler(InvalidExcelFormatError)
    def invalid_excel_format_handler(request: Request, exc: InvalidExcelFormatError):
        return JSONResponse(
            status_code=424,
            content={
                "error": exc.__class__.__name__,
                "detail": f"The Excel file format is invalid or corrupted. {str(exc)}"
            }
        )

    @app.exception_handler(ExcelValidationError)
    def excel_validation_error_handler(request: Request, exc: ExcelValidationError):
        return JSONResponse(
            status_code=424,
            content={
                "error": exc.__class__.__name__,
                "detail": f"Excel validation failed. {str(exc)}"
            }
        )

    @app.exception_handler(InvalidIdColumnError)
    def invalid_id_column_handler(request: Request, exc: InvalidIdColumnError):
        return JSONResponse(
            status_code=424,
            content={
                "error": exc.__class__.__name__,
                "detail": f"The 'id' column contains non-integer or invalid values. {str(exc)}"
            }
        )

    @app.exception_handler(IdNotFoundInTableError)
    def id_not_found_in_table_handler(request: Request, exc: IdNotFoundInTableError):
        return JSONResponse(
            status_code=424,
            content={
                "error": exc.__class__.__name__,
                "detail": f"One or more IDs from the Excel file do not exist in the database. {str(exc)}"
            }
        )

    @app.exception_handler(DoubleChangeError)
    def double_change_error_handler(request: Request, exc: DoubleChangeError):
        return JSONResponse(
            status_code=409,
            content={
                "error": exc.__class__.__name__,
                "detail": f"Inconsistent multiple changes detected in the same Excel cell. {str(exc)}"
            }
        )

    @app.exception_handler(DuplicateIdsInInputError)
    def duplicate_ids_error_handler(request: Request, exc: DuplicateIdsInInputError):
        return JSONResponse(
            status_code=422,
            content={
                "error": exc.__class__.__name__,
                "detail": f"Duplicate IDs found in the Excel input. {str(exc)}"
            }
        )

    @app.exception_handler(SheetViewMismatchError)
    def sheet_view_mismatch_handler(request: Request, exc: SheetViewMismatchError):
        return JSONResponse(
            status_code=424,
            content={
                "error": exc.__class__.__name__,
                "detail": f"Mismatch between Excel sheets and database views. {str(exc)}"
            }
        )

    @app.exception_handler(FileMismatchError)
    def file_mismatch_error_handler(request: Request, exc: FileMismatchError):
        return JSONResponse(
            status_code=424,
            content={
                "error": exc.__class__.__name__,
                "detail": f"Mismatch between files in directory and files in the views table. {str(exc)}"
            }
        )

    @app.exception_handler(IdMismatchError)
    def id_mismatch_error_handler(request: Request, exc: IdMismatchError):
        return JSONResponse(
            status_code=424,
            content={
                "error": exc.__class__.__name__,
                "detail": f"The IDs in the Excel file do not match the database view. {str(exc)}"
            }
        )

    @app.exception_handler(ColumnMismatchError)
    def column_mismatch_error_handler(request: Request, exc: ColumnMismatchError):
        return JSONResponse(
            status_code=424,
            content={
                "error": exc.__class__.__name__,
                "detail": f"The column names in Excel do not match the database view. {str(exc)}"
            }
        )

    @app.exception_handler(EmptyRowError)
    def empty_row_handler(request: Request, exc: EmptyRowError):
        return JSONResponse(
            status_code=424,
            content={
                "error": exc.__class__.__name__,
                "detail": f"An Excel row is completely empty. {str(exc)}"
            }
        )

    @app.exception_handler(UnnamedColumnError)
    def empty_column_handler(request: Request, exc: UnnamedColumnError):
        return JSONResponse(
            status_code=424,
            content={
                "error": exc.__class__.__name__,
                "detail": f"An Excel column is empty or unnamed. {str(exc)}"
            }
        )

    @app.exception_handler(InvalidColumnOrderError)
    def invalid_column_order_handler(request: Request, exc: InvalidColumnOrderError):
        return JSONResponse(
            status_code=424,
            content={
                "error": exc.__class__.__name__,
                "detail": f"{str(exc)}"
            }
        )

    @app.exception_handler(SchemaAlreadyCreatedError)
    def schema_already_created_handler(request : Request, exc: SchemaAlreadyCreatedError):
        return JSONResponse(
            status_code=400,
            content={
                "error": exc.__class__.__name__,
                "detail": f"{str(exc)}"
            }
        )
    
    @app.exception_handler(SchemaDoesNotExistError)
    def schema_does_not_exist_handler(request : Request, exc: SchemaDoesNotExistError):
        return JSONResponse(
            status_code=400,
            content={
                "error": exc.__class__.__name__,
                "detail": f"{str(exc)}"
            }
        )
    
    
    @app.exception_handler(ModifiedReadOnlyFile)
    def modified_read_only_file_handler(request: Request, exc: ModifiedReadOnlyFile):
        return JSONResponse(
            status_code=424,
            content={
                "error": exc.__class__.__name__,
                "detail": f"Attempted to modify read-only Excel file. {str(exc)}"
            }
        )