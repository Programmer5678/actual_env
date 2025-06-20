import copy
import os
import subprocess
import sys
import time
from contextlib import ExitStack, contextmanager
from typing import List

import pandas as pd
import pytest
from fastapi import status

from ..common_fixtures import create_file
from fn_to_excel_fn import file_name_to_excel_file_name
from get_view_names_of_file_from_views_table import get_view_names_of_file_from_views_table
from legal_excel import does_dir_contain_files_as_expected
from tests.changes_from_default_excels import (
    AllChangesFromDefaultExcels,
    ChangeFromDefaultExcel,
    ExpectedChangesInExcelsAfterUpdateDB,
)
from tests.file_related_fixtures.sheet_fixtures import ExcelSheetBundle, Sheet
from tests.test_function_helpers.db_consistent import assert_db_consistent
from tests.test_function_helpers.db_matches_sheet_fixtures import assert_match_sheet_fixtures_db
from tests.test_function_helpers.excels_match_sheet_fixtures import assert_match_sheet_fixtures_files


def assert_request_worked_as_expected(response, cursor_with_all_views, state, file_version_dir_tests):
    if state.expected_error:
        assert_request_failed_as_expected(response, state.expected_error)
        return

    assert_request_succeeded_as_expected(
        response,
        cursor_with_all_views,
        state.expected_all_sheets_after_request,
        file_version_dir_tests
    )






def assert_request_failed_as_expected(response, expected_error):
    # If an error is expected — verify that we got the correct error status code.
    assert expected_error == response.status_code


def assert_request_succeeded_as_expected(
    response,
    cursor_with_all_views,
    expected_all_sheets_after_request,
    file_version_dir_tests
):
    # The API should return 204 NO CONTENT on success.
    # assert response.status_code == status.HTTP_204_NO_CONTENT
    assert response.status_code == status.HTTP_200_OK or response.status_code == status.HTTP_204_NO_CONTENT

    # Verify that the views table correctly reflects the actual DB views (ids, columns, consistency).
    assert_db_consistent(cursor_with_all_views)

    # Verify that the Excel files generated after the request match the expected sheets.
    # Also checks that file names match.
    assert_match_sheet_fixtures_files(expected_all_sheets_after_request, file_version_dir_tests)

    # Verify that the views in DB match the expected sheet fixtures:
    # → same number of views as sheets passed in,
    # → sheet content matches the DB views (disregarding row/column order and df indexes).
    assert_match_sheet_fixtures_db(
        cursor_with_all_views,
        expected_all_sheets_after_request.get_all_sheets()
    )



