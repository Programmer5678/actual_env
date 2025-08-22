import pytest
from fastapi import status

from tests.conftest import ContextForTests
from backend.services.handle_update_ids_requests import (
    convert_what_to_add_to_what_to_change,
    convert_what_to_remove_to_what_to_change,
    remove_dups,
)
from .run_update_ids_test import run_update_ids_test
from ..run_api_tests.run_api_tests_related_classes import ApiRequestInput, UpdateIdsInputsToCalculateResponseValidation
from ..test_cases.parametrize_test_cases_update_ids import (
    change_ids_test_cases,
    remove_ids_test_cases,
    add_ids_test_cases,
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
def test_change_ids(context_for_tests_local: ContextForTests, ids_changes):
    request_input = ApiRequestInput.create_update_ids(
        context_for_tests_local=context_for_tests_local,
        api_method="put",
        api_url="/change_ids",
        ids_updates=ids_changes
    )

    run_update_ids_test(
        context_for_tests_local=context_for_tests_local,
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
def test_add_ids(context_for_tests_share_with_sync: ContextForTests, ids_additions):


    request_input = ApiRequestInput.create_update_ids(
        context_for_tests_local=context_for_tests_share_with_sync,
        api_method="post",
        api_url="/add_ids",
        ids_updates=ids_additions
    )

    run_update_ids_test(
        context_for_tests_local=context_for_tests_share_with_sync,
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
def test_change_ids_allow_dups_in_input(context_for_tests_local: ContextForTests, ids_changes_allow_dups):
    request_input = ApiRequestInput.create_update_ids(
        context_for_tests_local=context_for_tests_local,
        api_method="put",
        api_url="/change_ids_allow_dups_in_input",
        ids_updates=ids_changes_allow_dups
    )

    run_update_ids_test(
        context_for_tests_local=context_for_tests_local,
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
def test_add_ids_allow_dups_in_input(context_for_tests_local: ContextForTests, ids_additions_allow_dups):
    request_input = ApiRequestInput.create_update_ids(
        context_for_tests_local=context_for_tests_local,
        api_method="put",
        api_url="/add_ids_allow_dups_in_input",
        ids_updates=ids_additions_allow_dups
    )

    run_update_ids_test(
        context_for_tests_local=context_for_tests_local,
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
def test_remove_ids(context_for_tests_local: ContextForTests, ids_getting_removed):
    request_input = ApiRequestInput.create_update_ids(
        context_for_tests_local=context_for_tests_local,
        api_method="put",
        api_url="/remove_ids",
        ids_updates=ids_getting_removed
    )

    run_update_ids_test(
        context_for_tests_local=context_for_tests_local,
        inputs_to_calc_response_validation=make_inputs_to_calc_response_validation(
            ids_getting_removed,
            compute_fn=convert_what_to_remove_to_what_to_change
        ),
        request_input=request_input
    )











































