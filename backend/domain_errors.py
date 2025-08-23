# backend/domain_errors.py

class BaseDomainError(Exception):
    """Base class for all domain errors with HTTP metadata."""
    status_code: int = 400
    expose: bool = True  # whether safe to show the message to clients

    def __init__(self, message: str = None, details: dict | None = None):
        super().__init__(message or self.__class__.__name__)
        self.message = message or self.__class__.__name__
        self.details = details or {}


# Excel / sheet errors
class SheetNotFoundError(BaseDomainError):
    """Raised when a required Excel sheet is not found."""
    status_code = 424

class InvalidExcelFormatError(BaseDomainError):
    """Raised when the Excel file format is invalid or corrupted."""
    status_code = 424

class ExcelValidationError(BaseDomainError):
    """Base class for Excel validation errors."""
    status_code = 424

class EmptyRowError(ExcelValidationError):
    """Raised when an Excel row is completely empty."""
    pass

class UnnamedColumnError(ExcelValidationError):
    """Raised when an Excel column is empty or unnamed."""
    pass

class InvalidColumnOrderError(ExcelValidationError):
    """Raised when the first column is not 'id'."""
    pass

class InvalidIdColumnError(BaseDomainError):
    """Raised when the 'id' column cannot be converted to integers."""
    status_code = 424

class IdNotFoundInTableError(BaseDomainError):
    """Raised when an id exists in Excel but not in the database table."""
    status_code = 424

class DoubleChangeError(BaseDomainError):
    """Raised when a value is changed more than once inconsistently for the same cell."""
    status_code = 409

class DuplicateIdsInInputError(BaseDomainError):
    """Raised when duplicate IDs are found in the input for a given view."""
    status_code = 422

class SheetViewMismatchError(BaseDomainError):
    """Raised when Excel sheets and DB views do not match."""
    status_code = 424

class FileMismatchError(BaseDomainError):
    """Raised when files in dir mismatch the files in views table."""
    status_code = 424

class IdMismatchError(BaseDomainError):
    """Raised when the IDs in Excel do not match the view in the DB."""
    status_code = 424

class ColumnMismatchError(BaseDomainError):
    """Raised when the column names in Excel do not match the DB view."""
    status_code = 424

class SchemaAlreadyCreatedError(BaseDomainError):
    """Raised when trying to setup sql queries, but schema already created."""
    status_code = 400

class SchemaDoesNotExistError(BaseDomainError):
    """Raised when trying to discard sql queries, but schema does not exist - nothing to discard."""
    status_code = 400

class ModifiedReadOnlyFile(BaseDomainError):
    """Attempting to modify (as result of API request) a read-only file."""
    status_code = 424


# File errors
class FileCopyError(BaseDomainError):
    """Base class for file copy errors."""
    status_code = 400

class FileMissingError(FileCopyError):
    """Raised when a file is missing."""
    status_code = 404

class FilePermissionError(FileCopyError):
    """Raised when there is no permission to access a file."""
    status_code = 403

class FileLockedError(FileCopyError):
    """Raised when a file is locked and cannot be accessed."""
    status_code = 409


# new_views module
class MissingFilePathError(BaseDomainError):
    """Raised when creating_new_file=True but no file path is provided."""
    status_code = 422

class InvalidExcelFileSuffixError(BaseDomainError):
    """Raised when the file suffix is not .xlsx."""
    status_code = 422

class InvalidAbsolutePathError(BaseDomainError):
    """Raised when the provided path is not absolute."""
    status_code = 422

class FileAlreadyExistsError(BaseDomainError):
    """Raised when trying to create a file that already exists."""
    status_code = 409

class DuplicateLocalFileError(BaseDomainError):
    """Raised when the local file name already exists in file_sync."""
    status_code = 409

class DuplicateSheetError(BaseDomainError):
    """Raised when a sheet name already exists in another file."""
    status_code = 409

class FileValidationError(BaseDomainError):
    """Generic error when path validation fails unexpectedly."""
    status_code = 400
