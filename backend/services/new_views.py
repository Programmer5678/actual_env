import os
from fastapi import APIRouter, Depends, status
from api.dependencies import Dependencies, get_dependencies
from api.models.schemas import NewViews
from backend.db.db_view_metadata_changes import create_view
from backend.domain_errors import (
    FileMissingError,
    FilePermissionError,
    FileValidationError,
    ModifiedReadOnlyFile,
    MissingFilePathError,
    InvalidExcelFileSuffixError,
    InvalidAbsolutePathError,
    FileAlreadyExistsError,
    DuplicateLocalFileError,
    DuplicateSheetError,
)
from backend.files.dump_views_to_excel import dump_db_to_file
from backend.request_context import request_context
from backend.view_info import ViewInfo


def is_valid_creatable_path(path: str) -> bool:
    # normalize (removes trailing slashes, handles oddities)
    parent_dir = os.path.dirname(os.path.abspath(path))
    return os.path.isdir(parent_dir)


def validate_creatable_path(path: str):
    normalized_path = os.path.normpath(path)

    try:
        with open(normalized_path, "w"):
            pass
        os.remove(normalized_path)  # cleanup test file
    except PermissionError:
        raise FilePermissionError(f"No permission to create file at {path}")
    except FileNotFoundError:
        raise FileMissingError(f"Cannot create file at {path}: directory does not exist")
    except OSError as e:
        raise FileValidationError(f"Unexpected error while validating path {path}: {e}")


def validate_paths(new_views: NewViews):
    if not new_views.new_source_file_full_path:
        raise MissingFilePathError(
            "unprocessable entity. creating_new_file=true but no new_source_file_full_path was passed"
        )

    if not new_views.new_source_file_full_path.endswith(".xlsx"):
        raise InvalidExcelFileSuffixError(
            f"File {new_views.new_source_file_full_path} is not an Excel file suffix."
        )

    if not os.path.isabs(new_views.new_source_file_full_path):
        raise InvalidAbsolutePathError(
            f"Path {new_views.new_source_file_full_path} is not absolute"
        )

    normalized_path = os.path.normpath(new_views.new_source_file_full_path)

    if os.path.exists(normalized_path):
        raise FileAlreadyExistsError(f"Trying to create file {normalized_path} that already exists")

    validate_creatable_path(normalized_path)
    return normalized_path


def ensure_local_file_unique(new_views: NewViews, dependencies: Dependencies):
    # Ensure local file name is unique
    dependencies.cur.execute(
        "select * from file_sync where file_name = %s",
        (new_views.local_file_name,),
    )
    if dependencies.cur.fetchall():
        raise DuplicateLocalFileError(f"Local file with name {new_views.local_file_name} already exists")


def ensure_view_names_unique(new_views: NewViews, dependencies: Dependencies):
    # Ensure view names are unique
    for view_name in new_views.names:
        dependencies.cur.execute(
            "select file_name from views where name = %s",
            (view_name,),
        )
        query_res = dependencies.cur.fetchone()
        if query_res:
            file_name = query_res.file_name
            raise DuplicateSheetError(
                f"Trying to create sheet {view_name} that already exists in {file_name}. "
                "Please use a different name"
            )


def validate_new_views_when_creating_new_file(new_views: NewViews, dependencies: Dependencies):
    validate_paths(new_views)
    ensure_local_file_unique(new_views, dependencies)
    ensure_view_names_unique(new_views, dependencies)


def validate_new_views(new_views: NewViews, dependencies: Dependencies):
    """
    Validate and register a new file/sheet set based on NewViews input.
    """
    if new_views.creating_new_file:
        validate_new_views_when_creating_new_file(new_views, dependencies)
    else:
        # Ensure file exists if not creating new
        dependencies.cur.execute(
            "select * from file_sync where file_name = %s",
            (new_views.local_file_name,),
        )
        if not dependencies.cur.fetchall():
            raise FileMissingError(f"Local file with name {new_views.local_file_name} does not exist")


def new_views_add_file_to_file_sync_if_new(new_views: NewViews, dependencies: Dependencies):
    if new_views.creating_new_file:

        normalized_path = os.path.normpath(new_views.new_source_file_full_path)

        # Insert into file_sync
        dependencies.cur.execute(
            "insert into file_sync values(%s , %s)",
            (new_views.local_file_name, normalized_path),
        )


def new_views_create_views(new_views: NewViews, dependencies: Dependencies):
    new_view_infos = [
        ViewInfo.create(
            name=view_name,
            col_names=["id"],
            ids=[],
            file_name=new_views.local_file_name,
        )
        for view_name in new_views.names
    ]

    for vi in new_view_infos:
        create_view(dependencies.cur, vi)


# Add new file to file_sync table if needed, create new views (add to views table and create view as usual) and dump file
def new_views_core(new_views: NewViews, dependencies: Dependencies):

    new_views_add_file_to_file_sync_if_new(new_views, dependencies)
    new_views_create_views(new_views, dependencies)
    dump_db_to_file(dependencies, new_views.local_file_name)


def create_new_views(new_views: NewViews, dependencies: Dependencies):

    validate_new_views(new_views, dependencies)  # validate the new_views input

    with request_context(dependencies) as read_only_files:

        if new_views.local_file_name in read_only_files:
            raise ModifiedReadOnlyFile(
                f"Trying to modify read-only file: {new_views.local_file_name}"
            )

        new_views_core(new_views, dependencies)
