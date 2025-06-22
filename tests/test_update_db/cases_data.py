import pytest
from api.models.schemas import UpdateIdsSheet
from view_name_constants import VIEW1_NAME, VIEW2_NAME, VIEW3_NAME, VIEW4_NAME

change_ids_test_cases = [

    # T1: ChangeIds view1 to 1 2 3 4 5 6
    pytest.param([
        UpdateIdsSheet(ids=[1, 2, 3, 4, 5, 6], view_name=VIEW1_NAME)
    ], id="T1_basic_change_view1"),

    # T2: ChangeIds view2 to 8, 4, 1 (same ids)
    pytest.param([
        UpdateIdsSheet(ids=[8, 4, 1], view_name=VIEW2_NAME)
    ], id="T2_basic_change_view2"),

    # T3: ChangeIds view4 from empty → 4,5
    pytest.param([
        UpdateIdsSheet(ids=[4, 5], view_name=VIEW4_NAME)
    ], id="T3_add_ids_to_empty"),

    # T4: ChangeIds view1 to empty []
    pytest.param([
        UpdateIdsSheet(ids=[], view_name=VIEW1_NAME)
    ], id="T4_clear_sheet"),

    # T5: Multiple changes (view1→[], view2→8,4,1, view4→4,5)
    pytest.param([
        UpdateIdsSheet(ids=[], view_name=VIEW1_NAME),
        UpdateIdsSheet(ids=[8, 4, 1], view_name=VIEW2_NAME),
        UpdateIdsSheet(ids=[4, 5], view_name=VIEW4_NAME)
    ], id="T5_multiple_changes"),

    # T6: Add id not in table (view3→1,10)
    pytest.param([
        UpdateIdsSheet(ids=[1, 10], view_name=VIEW3_NAME)
    ], id="T6_add_nonexistent_id_one_sheet"),

    # T7: Add same nonexistent id in 2 sheets (id=10)
    pytest.param([
        UpdateIdsSheet(ids=[10], view_name=VIEW1_NAME),
        UpdateIdsSheet(ids=[10], view_name=VIEW2_NAME)
    ], id="T7_add_same_nonexistent_id_multiple_sheets"),

    # T8: Add different nonexistent ids in 2 sheets
    pytest.param([
        UpdateIdsSheet(ids=[10], view_name=VIEW1_NAME),
        UpdateIdsSheet(ids=[11], view_name=VIEW2_NAME)
    ], id="T8_add_different_nonexistent_ids"),

    # T9: Invalid change — duplicates in same sheet
    pytest.param([
        UpdateIdsSheet(ids=[1, 1], view_name=VIEW1_NAME)
    ], id="T9_invalid_duplicates"),

    # T10: Mixed valid/invalid (view1 invalid, view2 valid)
    pytest.param([
        UpdateIdsSheet(ids=[1, 1], view_name=VIEW1_NAME),
        UpdateIdsSheet(ids=[5], view_name=VIEW2_NAME)
    ], id="T10_mixed_valid_invalid"),

    # T11: Reorder existing ids
    pytest.param([
        UpdateIdsSheet(ids=[4, 1, 6], view_name=VIEW1_NAME)
    ], id="T11_reorder_ids"),

    # T12: Stress test — large number of ids (view4)
    pytest.param([
        UpdateIdsSheet(ids=list(range(1, 151)), view_name=VIEW4_NAME)
    ], id="T12_large_number_of_ids"),

    # T14: Same ids in multiple views (cross-view duplicates allowed?)
    pytest.param([
        UpdateIdsSheet(ids=[1, 2, 3], view_name=VIEW1_NAME),
        UpdateIdsSheet(ids=[1, 2, 3], view_name=VIEW2_NAME)
    ], id="T14_same_ids_multiple_views"),

    # T15: Empty change request (no sheets)
    pytest.param([], id="T15_empty_request"),
]

add_ids_test_cases = [

    # T1: Add single id=7 to view1
    pytest.param([
        UpdateIdsSheet(ids=[7], view_name=VIEW1_NAME)
    ], id="T1_add_single_id_view1"),

    # T2: Add multiple ids=2,3,5 to view1
    pytest.param([
        UpdateIdsSheet(ids=[2, 3, 5], view_name=VIEW1_NAME)
    ], id="T2_add_multiple_ids_view1"),

    # T3: Add ids=1,4 to empty view4
    pytest.param([
        UpdateIdsSheet(ids=[1, 4], view_name=VIEW4_NAME)
    ], id="T3_add_ids_to_empty_view4"),

    # T4: Add nonexistent ids=10,11 to view1
    pytest.param([
        UpdateIdsSheet(ids=[10, 11], view_name=VIEW1_NAME)
    ], id="T4_add_nonexistent_ids_view1"),

    # T5: Add nonexistent ids=10,11 to view1 and view3 (same ids)
    pytest.param([
        UpdateIdsSheet(ids=[10, 11], view_name=VIEW1_NAME),
        UpdateIdsSheet(ids=[10, 11], view_name=VIEW3_NAME)
    ], id="T5_add_nonexistent_ids_two_sheets"),

    # T6: Add id exists=7 and id not exists=10 to view1
    pytest.param([
        UpdateIdsSheet(ids=[7, 10], view_name=VIEW1_NAME)
    ], id="T6_add_mixed_existing_and_new_id_view1"),

    # T7: Add mixed existing/nonexistent ids to multiple sheets
    pytest.param([
        UpdateIdsSheet(ids=[4, 112], view_name=VIEW1_NAME),
        UpdateIdsSheet(ids=[5, 100], view_name=VIEW2_NAME)
    ], id="T7_add_mixed_existing_and_new_ids_multiple_sheets"),

    # --- Negative / invalid tests ---

    # T8: Add duplicate ids in same sheet (should error)
    pytest.param([
        UpdateIdsSheet(ids=[5, 5, 7], view_name=VIEW1_NAME)
    ], id="T8_invalid_duplicate_ids_same_sheet"),

    # T9: Add duplicate ids across sheets (if disallowed)
    pytest.param([
        UpdateIdsSheet(ids=[8, 9], view_name=VIEW1_NAME),
        UpdateIdsSheet(ids=[8, 10], view_name=VIEW2_NAME)
    ], id="T9_invalid_duplicate_ids_across_sheets"),

    # T10: Add empty id list to a sheet (allowed)
    pytest.param([
        UpdateIdsSheet(ids=[], view_name=VIEW3_NAME)
    ], id="T10_add_empty_id_list"),

    # --- Subtle duplicates tests ---

    # T11: Add id=1 to view1 where id=1 already exists (should error)
    pytest.param([
        UpdateIdsSheet(ids=[1], view_name=VIEW1_NAME)
    ], id="T11_add_existing_id_to_same_view"),

    # T12: Add ids=[1, 10] to view1 (1 exists, 10 new) should error due to 1
    pytest.param([
        UpdateIdsSheet(ids=[1, 10], view_name=VIEW1_NAME)
    ], id="T12_add_mixed_existing_and_new_id_same_view"),

    # T13: Add id=5 to view1 and also to view2 (allowed if cross-view duplicates allowed)
    pytest.param([
        UpdateIdsSheet(ids=[5], view_name=VIEW1_NAME),
        UpdateIdsSheet(ids=[5], view_name=VIEW2_NAME)
    ], id="T13_add_existing_id_to_multiple_views"),

    # --- Order sensitivity tests ---

    # T14: Add new ids in reversed order to view1
    pytest.param([
        UpdateIdsSheet(ids=[1001, 1000, 1002], view_name=VIEW1_NAME)
    ], id="T14_add_new_ids_reversed_order"),

    # T15: Add new ids in mixed order to view2
    pytest.param([
        UpdateIdsSheet(ids=[2003, 2001, 2002], view_name=VIEW2_NAME)
    ], id="T15_add_new_ids_mixed_order"),

    # --- Stress test ---

    # T16: Add large number of new ids to view4 (3000 to 3100)
    pytest.param([
        UpdateIdsSheet(ids=list(range(3000, 3101)), view_name=VIEW4_NAME)
    ], id="T16_large_number_of_new_ids_added"),
]

remove_ids_test_cases = [

    # T1: Basic remove single id
    pytest.param([
        UpdateIdsSheet(ids=[1], view_name=VIEW1_NAME)
    ], id="T1_remove_single_id"),

    # T2: Multiple removes across sheets
    pytest.param([
        UpdateIdsSheet(ids=[1], view_name=VIEW1_NAME),
        UpdateIdsSheet(ids=[1], view_name=VIEW2_NAME)
    ], id="T2_remove_multiple_sheets"),

    # T3: Remove ids that aren't in sheet — should be fine
    pytest.param([
        UpdateIdsSheet(ids=[1, 2, 3, 4, 5], view_name=VIEW1_NAME)
    ], id="T3_remove_nonexistent_ids_in_sheet"),

    # T4: Remove ALL ids from a sheet
    pytest.param([
        UpdateIdsSheet(ids=[1, 4, 8], view_name=VIEW3_NAME)
    ], id="T4_remove_all_ids_in_sheet"),

    # T5: Remove nothing (empty list)
    pytest.param([
        UpdateIdsSheet(ids=[], view_name=VIEW3_NAME)
    ], id="T5_remove_nothing_from_non_empty_sheet"),

    # T6: Remove nothing from empty sheet
    pytest.param([
        UpdateIdsSheet(ids=[], view_name=VIEW4_NAME)
    ], id="T6_remove_nothing_from_empty_sheet"),

    # T7: Remove ids that aren't in sheet from empty sheet — should be fine
    pytest.param([
        UpdateIdsSheet(ids=[1, 2, 3], view_name=VIEW4_NAME)
    ], id="T7_remove_nonexistent_from_empty_sheet"),

    # T8: Remove ids that don't exist in table at all — should be fine
    pytest.param([
        UpdateIdsSheet(ids=[10], view_name=VIEW1_NAME)
    ], id="T8_remove_nonexistent_id_not_in_table"),

    # T9: Mixed — substantial remove + non-existent id + id in table but not in this sheet
    pytest.param([
        UpdateIdsSheet(ids=[10, 1, 5], view_name=VIEW1_NAME)
    ], id="T9_mixed_removal_ids"),

    # T10: Remove with duplicate ids — should be fine
    pytest.param([
        UpdateIdsSheet(ids=[1, 2, 1, 1, 3], view_name=VIEW1_NAME)
    ], id="T10_remove_with_duplicate_ids"),

    # T11: Remove ids from multiple sheets including one empty sheet
    pytest.param([
        UpdateIdsSheet(ids=[1, 4], view_name=VIEW1_NAME),
        UpdateIdsSheet(ids=[5, 6], view_name=VIEW2_NAME),
        UpdateIdsSheet(ids=[2], view_name=VIEW4_NAME)  # empty sheet
    ], id="T11_remove_multiple_sheets_including_empty"),

    # T12: Remove same id across multiple sheets (cross-view)
    pytest.param([
        UpdateIdsSheet(ids=[1], view_name=VIEW1_NAME),
        UpdateIdsSheet(ids=[1], view_name=VIEW2_NAME),
        UpdateIdsSheet(ids=[1], view_name=VIEW3_NAME)
    ], id="T12_remove_same_id_multiple_sheets"),

    # T13: Remove large batch of ids (stress test)
    pytest.param([
        UpdateIdsSheet(ids=list(range(1, 101)), view_name=VIEW1_NAME)
    ], id="T13_large_batch_remove"),

    # T14: Remove from all views — full system test
    pytest.param([
        UpdateIdsSheet(ids=[6, 1, 4], view_name=VIEW1_NAME),
        UpdateIdsSheet(ids=[1, 6, 7], view_name=VIEW2_NAME),
        UpdateIdsSheet(ids=[1, 4, 8], view_name=VIEW3_NAME),
        UpdateIdsSheet(ids=[1, 2], view_name=VIEW4_NAME)
    ], id="T14_remove_from_all_views"),

    # T15: Empty remove request (no sheets)
    pytest.param([], id="T15_empty_remove_request"),
]

simple_changes_test_cases = [
    # Simple no change — default state
    simple_no_change = AllChangesFromDefaultExcels({})  
    # No changes at all. the sheets are the default vanilla sheet_view1_file1, sheet_view2_file1, sheet_view3_file2, sheet_view4_file3 
    # - so the files exact same as db --> so simulate no changes sinse last update_db()

    # Changing a cell visible in one view — simplest change
    simple_single_cell_change = AllChangesFromDefaultExcels({
        ChangeFromDefaultExcel(id=1, col_name="col5", sheet_name=VIEW1_NAME, cell_value="CHANGE")
    })

    # Changing same cell multiple sheets of same file — view1 and view2 of file1
    multi_sheet_same_file_change = AllChangesFromDefaultExcels({
        ChangeFromDefaultExcel(id=1, col_name="col1", sheet_name=VIEW1_NAME, cell_value="CHANGE"),
        ChangeFromDefaultExcel(id=1, col_name="col1", sheet_name=VIEW2_NAME, cell_value="CHANGE"),
    })


    # Duplicate case of multi sheet same file (kept for exact 14 test cases)
    multi_sheet_same_file_change_duplicate = AllChangesFromDefaultExcels({
        ChangeFromDefaultExcel(id=1, col_name="col1", sheet_name=VIEW1_NAME, cell_value="CHANGE"),
        ChangeFromDefaultExcel(id=1, col_name="col1", sheet_name=VIEW2_NAME, cell_value="CHANGE"),
    })


    # Changing same cell everywhere
    change_everywhere = AllChangesFromDefaultExcels({
        ChangeFromDefaultExcel(id=1, col_name="col1", sheet_name=VIEW1_NAME, cell_value="CHANGE"),
        ChangeFromDefaultExcel(id=1, col_name="col1", sheet_name=VIEW2_NAME, cell_value="CHANGE"),
        ChangeFromDefaultExcel(id=1, col_name="col1", sheet_name=VIEW3_NAME, cell_value="CHANGE"),
    })

    # Changing multiple cells at same time
    multi_cell_change = AllChangesFromDefaultExcels({
        ChangeFromDefaultExcel(id=1, col_name="col5", sheet_name=VIEW1_NAME, cell_value="CHANGE"),
        ChangeFromDefaultExcel(id=1, col_name="col1", sheet_name=VIEW3_NAME, cell_value="CHANGE"),
    })

    # Changing to Hebrew
    hebrew_change = AllChangesFromDefaultExcels({
        ChangeFromDefaultExcel(id=1, col_name="col1", sheet_name=VIEW3_NAME, cell_value="שינוי"),
    })

    # Changing to blank (deleting a cell)
    blank_change = AllChangesFromDefaultExcels({
        ChangeFromDefaultExcel(id=1, col_name="col1", sheet_name=VIEW3_NAME, cell_value=""),
    })

    # Changing from blank to "CHANGE"
    from_blank_to_value = AllChangesFromDefaultExcels({
        ChangeFromDefaultExcel(id=4, col_name="col5", sheet_name=VIEW1_NAME, cell_value="CHANGE"),
    })

    # Extra spaces in cell — should be consistent and return success
    extra_spaces_in_cell = AllChangesFromDefaultExcels({
        ChangeFromDefaultExcel(id=1, col_name="col1", sheet_name=VIEW1_NAME, cell_value="        CHANGE          "),
        ChangeFromDefaultExcel(id=1, col_name="col1", sheet_name=VIEW2_NAME, cell_value="CHANGE"),
    })

    # Inconsistent changes — 409 conflict
    inconsistent_conflict_1 = AllChangesFromDefaultExcels({
        ChangeFromDefaultExcel(id=1, col_name="col1", sheet_name=VIEW1_NAME, cell_value="CHANGE"),
        ChangeFromDefaultExcel(id=1, col_name="col1", sheet_name=VIEW3_NAME, cell_value="שינוי"),
    })

    # Inconsistent changes — 409 conflict + change everywhere
    inconsistent_conflict_everywhere = AllChangesFromDefaultExcels({
        ChangeFromDefaultExcel(id=1, col_name="col1", sheet_name=VIEW1_NAME, cell_value="CHANGE"),
        ChangeFromDefaultExcel(id=1, col_name="col1", sheet_name=VIEW2_NAME, cell_value="CHANGE"),
        ChangeFromDefaultExcel(id=1, col_name="col1", sheet_name=VIEW3_NAME, cell_value="שינוי"),
    })

    # Inconsistent changes — 409 conflict + change everywhere + change to blank
    inconsistent_conflict_blank = AllChangesFromDefaultExcels({
        ChangeFromDefaultExcel(id=1, col_name="col1", sheet_name=VIEW1_NAME, cell_value="CHANGE"),
        ChangeFromDefaultExcel(id=1, col_name="col1", sheet_name=VIEW2_NAME, cell_value="CHANGE"),
        ChangeFromDefaultExcel(id=1, col_name="col1", sheet_name=VIEW3_NAME, cell_value=""),
    })

    # Inconsistent changes — 409 conflict + different cells
    inconsistent_conflict_different_cells = AllChangesFromDefaultExcels({
        ChangeFromDefaultExcel(id=4, col_name="col5", sheet_name=VIEW1_NAME, cell_value="CHANGE"),
        ChangeFromDefaultExcel(id=4, col_name="col5", sheet_name=VIEW3_NAME, cell_value="CHANGE2"),
    })

    # AllChangesFromDefaultExcels and parameterization exactly as originally defined
]
