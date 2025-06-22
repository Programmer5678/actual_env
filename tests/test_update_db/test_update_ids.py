# import pytest

# from tests.test_update_db.models import ApiRequestInput
# from tests.test_update_db.api_test_runner import run_update_ids_test
# from tests.test_update_db.cases_data import (
#     change_ids_test_cases,
#     add_ids_test_cases,
#     remove_ids_test_cases
# )
# from tests.test_update_db.assertions import make_inputs_to_calc_validation
# from tests.test_update_db.api_test_runner import (
#     convert_what_to_add_to_what_to_change,
#     convert_what_to_remove_to_what_to_change,
#     remove_dups
# )

# # --- Test: change_ids
# @pytest.mark.parametrize("ids_changes", change_ids_test_cases)
# def test_change_ids(test_context, ids_changes):
#     request_input = ApiRequestInput(
#         excel_sheets_for_context=test_context.all_sheets_fixture,
#         api_method="put",
#         api_url="/change_ids",
#         payload=[x.model_dump() for x in ids_changes]
#     )
#     inputs = make_inputs_to_calc_validation(
#         sheet_updates=ids_changes,
#         compute_fn=lambda x, cursor: x,
#         should_error_on_duplicates=True
#     )
#     run_update_ids_test(test_context, inputs, request_input)

# # --- Test: add_ids
# @pytest.mark.parametrize("ids_additions", add_ids_test_cases)
# def test_add_ids(test_context, ids_additions):
#     request_input = ApiRequestInput(
#         excel_sheets_for_context=test_context.all_sheets_fixture,
#         api_method="post",
#         api_url="/add_ids",
#         payload=[x.model_dump() for x in ids_additions]
#     )
#     inputs = make_inputs_to_calc_validation(
#         sheet_updates=ids_additions,
#         compute_fn=convert_what_to_add_to_what_to_change,
#         should_error_on_duplicates=True
#     )
#     run_update_ids_test(test_context, inputs, request_input)

# # --- Test: change_ids_allow_dups_in_input
# @pytest.mark.parametrize("ids_changes_allow_dups", change_ids_test_cases)
# def test_change_ids_allow_dups_in_input(test_context, ids_changes_allow_dups):
#     request_input = ApiRequestInput(
#         excel_sheets_for_context=test_context.all_sheets_fixture,
#         api_method="put",
#         api_url="/change_ids_allow_dups_in_input",
#         payload=[x.model_dump() for x in ids_changes_allow_dups]
#     )
#     inputs = make_inputs_to_calc_validation(
#         sheet_updates=ids_changes_allow_dups,
#         compute_fn=lambda x, cursor: remove_dups(x)
#     )
#     run_update_ids_test(test_context, inputs, request_input)

# # --- Test: add_ids_allow_dups_in_input
# @pytest.mark.parametrize("ids_additions_allow_dups", add_ids_test_cases)
# def test_add_ids_allow_dups_in_input(test_context, ids_additions_allow_dups):
#     request_input = ApiRequestInput(
#         excel_sheets_for_context=test_context.all_sheets_fixture,
#         api_method="put",
#         api_url="/add_ids_allow_dups_in_input",
#         payload=[x.model_dump() for x in ids_additions_allow_dups]
#     )
#     inputs = make_inputs_to_calc_validation(
#         sheet_updates=ids_additions_allow_dups,
#         compute_fn=convert_what_to_add_to_what_to_change,
#         compute_kwargs={"remove_duplicates": True}
#     )
#     run_update_ids_test(test_context, inputs, request_input)

# # --- Test: remove_ids
# @pytest.mark.parametrize("ids_getting_removed", remove_ids_test_cases)
# def test_remove_ids(test_context, ids_getting_removed):
#     request_input = ApiRequestInput(
#         excel_sheets_for_context=test_context.all_sheets_fixture,
#         api_method="put",
#         api_url="/remove_ids",
#         payload=[x.model_dump() for x in ids_getting_removed]
#     )
#     inputs = make_inputs_to_calc_validation(
#         sheet_updates=ids_getting_removed,
#         compute_fn=convert_what_to_remove_to_what_to_change
#     )
#     run_update_ids_test(test_context, inputs, request_input)
