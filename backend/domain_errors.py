class SheetNotFoundError(Exception):
    pass
    
class InvalidExcelFormatError(Exception):
    pass

class ExcelValidationError(Exception):
    """Base class for Excel validation errors."""
    pass

class EmptyRowError(ExcelValidationError):
    """Raised when an Excel row is completely empty."""
    pass

class UnnamedColumnError(ExcelValidationError):
    """Raised when an Excel column is empty or unnamed."""
    pass

class InvalidColumnOrderError(ExcelValidationError):
    """Raised when the first column is not 'id'."""
    pass

class InvalidIdColumnError(Exception):
    """Raised when the 'id' column cannot be converted to integers."""
    pass

class IdNotFoundInTableError(Exception):
    """Raised when an id exists in Excel but not in the database table."""
    pass

class DoubleChangeError(Exception):
    """Raised when a value is changed more than once inconsistently for the same cell."""
    pass

class DuplicateIdsInInputError(Exception):
    """Raised when duplicate IDs are found in the input for a given view."""
    pass

class SheetViewMismatchError(Exception):
    """Raised when Excel sheets and DB views do not match."""
    pass

class FileMismatchError(Exception):
    """Raised when files in dir mismatch the files in views table"""
    pass

class IdMismatchError(Exception):
    """Raised when the IDs in Excel do not match the view in the DB."""
    pass

class ColumnMismatchError(Exception):
    """Raised when the column names in Excel do not match the DB view."""
    pass


class SchemaAlreadyCreatedError(Exception):
    """ Raised when trying to setup sql queries, but schema already created"""
    pass

class SchemaDoesNotExistError(Exception):
    """Raised when trying to discard sql queries, but schema does not exist - nothing to discard"""
    pass



class FileCopyError(Exception):
    """Base class for file copy errors."""
    pass

class FileMissingError(FileCopyError):
    pass

class FilePermissionError(FileCopyError):
    pass

class FileLockedError(FileCopyError):
    pass

class ModifiedReadOnlyFile(Exception):
    "attempting to modify(as result of api request) a read-only file"
    pass