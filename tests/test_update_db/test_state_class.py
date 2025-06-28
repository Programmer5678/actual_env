from fastapi import status                      # Used in response.status_code == status.HTTP_204_NO_CONTENT
import pytest                                   # Used for the `@pytest.mark.parametrize` decorators (even if commented)
from legal_excel import does_dir_contain_files_as_expected  # Used in assert_directory_files_match
from fn_to_excel_fn import file_name_to_excel_file_name     # Used indirectly via assertions down the call chain
from get_view_names_of_file_from_views_table import get_view_names_of_file_from_views_table  # Referenced (though commented out)

from tests.assert_request_worked_as_expected.db_consistent import assert_db_consistent
from tests.assert_request_worked_as_expected.excels_match_sheet_fixtures import assert_match_sheet_fixtures_files
from tests.assert_request_worked_as_expected.db_matches_sheet_fixtures import assert_match_sheet_fixtures_db
from contextlib import ExitStack, contextmanager
from tests.file_related_fixtures.sheet_fixtures import ExcelSheetBundle, Sheet
from typing import List
from ..common_fixtures import create_temp_file
import pandas as pd
import subprocess

import copy

from tests.changes_in_cell_content_excels import ExpectedChangesInCellContentAfterUpdateDB, AllChangeInCellContentExcels, ChangeInCellContentExcel

import sys
import os

import time

class CellContentChangesUpdateDBTestState:
    def __init__(self, all_sheets_fixture, changes_in_cell_content):
        self.all_sheets_fixture = all_sheets_fixture
        self.changes_in_cell_content = changes_in_cell_content

        # Sheets after applying requested changes (used to create input excels)
        self.all_sheets_after_implementing_changes = copy.deepcopy(all_sheets_fixture)
        self.all_sheets_after_implementing_changes.implement_changes_in_cell_content_excel(changes_in_cell_content)


        # Expected changes that the system should apply after update_db
        self.expected_changes_after_request = ExpectedChangesInCellContentAfterUpdateDB(changes_in_cell_content)

        # If the test should fail — expected error code
        self.expected_error = self.expected_changes_after_request.error

        # Sheets we expect to exist after successful update_db (only if not an error case)
        if not self.expected_error:
            self.expected_all_sheets_after_request = copy.deepcopy(all_sheets_fixture)
            self.expected_all_sheets_after_request.implement_changes(self.expected_changes_after_request)
        else:
            self.expected_all_sheets_after_request = None