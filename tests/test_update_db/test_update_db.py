import copy
import os
import sys
from contextlib import contextmanager

import pandas as pd
import pytest
from fastapi import status

from ..common_fixtures import create_temp_file
from tests.assert_request_worked_as_expected.assert_request_worked_as_expected import assert_request_succeeded_as_expected
from .create_temp_files_context_managers import create_temp_excel_files_based_on_all_sheets
from tests.changes_in_cell_content_excels import (
    AllChangeInCellContentExcels,
    ChangeInCellContentExcel,
    ExpectedChangesInCellContentAfterUpdateDB,
)
from tests.assert_request_worked_as_expected.db_consistent import assert_db_consistent
from tests.assert_request_worked_as_expected.db_matches_sheet_fixtures import assert_match_sheet_fixtures_db
from tests.assert_request_worked_as_expected.excels_match_sheet_fixtures import assert_match_sheet_fixtures_files
from tests.file_related_fixtures.sheet_fixtures import ExcelSheetBundle, Sheet
from .test_state_class import CellContentChangesUpdateDBTestState
from tests.conftest import ContextForTests

from ..view_name_constants import VIEW1_NAME, VIEW2_NAME, VIEW3_NAME, VIEW4_NAME
from api.models.schemas import UpdateIdsSheet, ChangeIdsResponse

from typing import Callable, Optional, List, Literal, Dict, Union


from dataclasses import dataclass

from handle_ids import convert_what_to_add_to_what_to_change, convert_what_to_remove_to_what_to_change, remove_dups
from view_info import ViewInfo


from .update_ids_test_df_utils import compute_expected_mytb_df, replace_table_df_in_all_sheets


from df_helpers import compare_dataframes_sorted

from collections import namedtuple
import pytest
import copy

from ..run_api_tests_related_classes import ApiRequestInput, ApiResponseValidation, UpdateIdsInputsToCalculateResponseValidation


from ..run_api_tests import run_api_test

from ..run_update_ids_test import run_update_ids_test

from ..parametrize_test_cases_update_db import changes_in_cell_content, update_and_remove_sheets_test_cases, modify_sheet_cols_test_cases, modify_sheets_ids_test_cases
from ..parametrize_test_cases_update_ids import  change_ids_test_cases,  remove_ids_test_cases, add_ids_test_cases







@contextmanager
def mute_stdout():
    saved_stdout = sys.stdout
    sys.stdout = open(os.devnull, 'w')
    try:
        yield
    finally:
        sys.stdout.close()
        sys.stdout = saved_stdout


















































































































@pytest.mark.parametrize("changes_in_cell_content", changes_in_cell_content )
def test_cell_content_changes_update_db(test_context: ContextForTests, changes_in_cell_content):
    """
    Test a simple set of changes via /update_db API.

    It builds the test state (expected sheets + input sheets),
    runs /update_db, and asserts the system behaves as expected.
    """
    state = CellContentChangesUpdateDBTestState(test_context.all_sheets_fixture, changes_in_cell_content)

    response_validation = ApiResponseValidation(
        expected_error_status_code=state.expected_error,
        expected_success_status_code=status.HTTP_204_NO_CONTENT,
        expected_final_sheets=state.expected_all_sheets_after_request,
        assert_response_body_fn=None  # No assertions needed for response body as we expected a 204 no content- no body
    )

    request_input = ApiRequestInput(
        sheets_for_request=state.all_sheets_after_implementing_changes,
        api_method="put",
        api_url="/update_db",
        payload=None
    )

    run_api_test(
        test_context=test_context,
        request_input=request_input,
        response_validation=response_validation
    )





























# Helper to create validation input object for run_update_ids_test
def make_inputs_to_calc_response_validation(
    sheet_updates,
    compute_fn,
    should_error_on_duplicates=False,
    compute_kwargs=None
):
    return UpdateIdsInputsToCalculateResponseValidation(
        sheet_updates_for_api=sheet_updates,
        compute_ids_changes_fn=compute_fn,
        should_error_on_duplicates=should_error_on_duplicates,
        compute_ids_changes_kwargs=compute_kwargs
    )


# --- Test: change_ids
# Sends PUT request to /change_ids
# Verifies response matches expected changes (with duplicates error check)
@pytest.mark.parametrize("ids_changes", change_ids_test_cases)
def test_change_ids(test_context: ContextForTests, ids_changes):
    request_input = ApiRequestInput.create_update_ids(
        test_context=test_context,
        api_method="put",
        api_url="/change_ids",
        ids_updates=ids_changes
    )

    run_update_ids_test(
        test_context=test_context,
        inputs_to_calc_response_validation=make_inputs_to_calc_response_validation(
            ids_changes,
            compute_fn=lambda x, cursor: x,
            should_error_on_duplicates=True
        ),
        request_input=request_input
    )


# --- Test: add_ids
# Sends POST request to /add_ids
# Verifies response adds IDs correctly (with duplicates error check)
@pytest.mark.parametrize("ids_additions", add_ids_test_cases)
def test_add_ids(test_context: ContextForTests, ids_additions):
    request_input = ApiRequestInput.create_update_ids(
        test_context=test_context,
        api_method="post",
        api_url="/add_ids",
        ids_updates=ids_additions
    )

    run_update_ids_test(
        test_context=test_context,
        inputs_to_calc_response_validation=make_inputs_to_calc_response_validation(
            ids_additions,
            compute_fn=convert_what_to_add_to_what_to_change,
            should_error_on_duplicates=True
        ),
        request_input=request_input
    )


# --- Test: change_ids_allow_dups_in_input
# Sends PUT request to /change_ids_allow_dups_in_input
# Verifies response allows duplicates and handles them by removing
@pytest.mark.parametrize("ids_changes_allow_dups", change_ids_test_cases)
def test_change_ids_allow_dups_in_input(test_context: ContextForTests, ids_changes_allow_dups):
    request_input = ApiRequestInput.create_update_ids(
        test_context=test_context,
        api_method="put",
        api_url="/change_ids_allow_dups_in_input",
        ids_updates=ids_changes_allow_dups
    )

    run_update_ids_test(
        test_context=test_context,
        inputs_to_calc_response_validation=make_inputs_to_calc_response_validation(
            ids_changes_allow_dups,
            compute_fn=lambda x, cursor: remove_dups(x)
        ),
        request_input=request_input
    )


# --- Test: add_ids_allow_dups_in_input
# Sends PUT request to /add_ids_allow_dups_in_input
# Verifies response allows duplicates and removes them using kwargs
@pytest.mark.parametrize("ids_additions_allow_dups", add_ids_test_cases)
def test_add_ids_allow_dups_in_input(test_context: ContextForTests, ids_additions_allow_dups):
    request_input = ApiRequestInput.create_update_ids(
        test_context=test_context,
        api_method="put",
        api_url="/add_ids_allow_dups_in_input",
        ids_updates=ids_additions_allow_dups
    )

    run_update_ids_test(
        test_context=test_context,
        inputs_to_calc_response_validation=make_inputs_to_calc_response_validation(
            ids_additions_allow_dups,
            compute_fn=convert_what_to_add_to_what_to_change,
            compute_kwargs={"remove_duplicates": True}
        ),
        request_input=request_input
    )


# --- Test: remove_ids
# Sends PUT request to /remove_ids
# Verifies response correctly removes specified IDs
@pytest.mark.parametrize("ids_getting_removed", remove_ids_test_cases)
def test_remove_ids(test_context: ContextForTests, ids_getting_removed):
    request_input = ApiRequestInput.create_update_ids(
        test_context=test_context,
        api_method="put",
        api_url="/remove_ids",
        ids_updates=ids_getting_removed
    )

    run_update_ids_test(
        test_context=test_context,
        inputs_to_calc_response_validation=make_inputs_to_calc_response_validation(
            ids_getting_removed,
            compute_fn=convert_what_to_remove_to_what_to_change
        ),
        request_input=request_input
    )











































