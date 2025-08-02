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

from tests.create_temp_files_context_managers import create_temp_file
from backend.files.fn_to_excel_fn import file_name_to_excel_file_name
from backend.db.get_view_names_of_file_from_views_table import get_view_names_of_file_from_views_table
from backend.files.legal_excel import does_dir_contain_files_as_expected
from tests.changes_in_cell_content_excels import (
    AllChangeInCellContentExcels,
    ChangeInCellContentExcel,
    ExpectedChangesInCellContentAfterUpdateDB,
)
from tests.fixtures.file_related_fixtures.sheet_fixtures import ExcelSheetBundle, Sheet
from tests.assert_request_worked_as_expected.db_consistent import assert_db_consistent
from tests.assert_request_worked_as_expected.db_matches_sheet_fixtures import assert_match_sheet_fixtures_db
from tests.assert_request_worked_as_expected.excels_match_sheet_fixtures import assert_match_sheet_fixtures_files


def assert_request_failed_as_expected(response, expected_error):
    # If an error is expected — verify that we got the correct error status code.
    assert expected_error == response.status_code

def assert_request_succeeded_as_expected(
    context_for_tests_local,
    response,
    response_validation
):
    assert response.status_code == response_validation.expected_success_status_code
    # Verify that the views table correctly reflects the actual DB views (ids, columns, consistency).
    assert_db_consistent(context_for_tests_local.cursor_with_all_views)

    # Verify that the Excel files generated after the request match the expected sheets.
    # Also checks that file names match.
    assert_match_sheet_fixtures_files(response_validation.expected_final_sheets,  context_for_tests_local.file_version_dir_tests )

    # Verify that the views in DB match the expected sheet fixtures:
    # → same number of views as sheets passed in,
    # → sheet content matches the DB views (disregarding row/column order and df indexes).
    assert_match_sheet_fixtures_db(
        context_for_tests_local.cursor_with_all_views,
        response_validation.expected_final_sheets.get_all_sheets()
    )



