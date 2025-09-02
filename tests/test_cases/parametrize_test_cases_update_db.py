# Simple no change — default state
from collections import namedtuple
import pytest
from api.models.schemas import UpdateIdsSheet
from tests.changes_in_cell_content_excels import AllChangeInCellContentExcels, ChangeInCellContentExcel
from tests.view_name_constants import VIEW1_NAME, VIEW2_NAME, VIEW3_NAME, VIEW4_NAME


SheetNameAndFileName = namedtuple("SheetNameAndFileName", ["sheet_name", "file_name"])


simple_no_change = AllChangeInCellContentExcels({})  
# No changes at all. the sheets are the default vanilla sheet_view1_file1, sheet_view2_file1, sheet_view3_file2, sheet_view4_file3 
# - so the files exact same as db --> so simulate no changes sinse last update_db()

# Changing a cell visible in one view — simplest change
simple_single_cell_change = AllChangeInCellContentExcels({
    ChangeInCellContentExcel(id=1, col_name="col5", sheet_name=VIEW1_NAME, cell_value="CHANGE")
})

# Changing same cell multiple sheets of same file — view1 and view2 of file1
multi_sheet_same_file_change = AllChangeInCellContentExcels({
    ChangeInCellContentExcel(id=1, col_name="עמודה 1", sheet_name=VIEW1_NAME, cell_value="CHANGE"),
    ChangeInCellContentExcel(id=1, col_name="עמודה 1", sheet_name=VIEW2_NAME, cell_value="CHANGE"),
})


# Duplicate case of multi sheet same file (kept for exact 14 test cases)
multi_sheet_same_file_change_duplicate = AllChangeInCellContentExcels({
    ChangeInCellContentExcel(id=1, col_name="עמודה 1", sheet_name=VIEW1_NAME, cell_value="CHANGE"),
    ChangeInCellContentExcel(id=1, col_name="עמודה 1", sheet_name=VIEW2_NAME, cell_value="CHANGE"),
})


# Changing same cell everywhere
change_everywhere = AllChangeInCellContentExcels({
    ChangeInCellContentExcel(id=1, col_name="עמודה 1", sheet_name=VIEW1_NAME, cell_value="CHANGE"),
    ChangeInCellContentExcel(id=1, col_name="עמודה 1", sheet_name=VIEW2_NAME, cell_value="CHANGE"),
    ChangeInCellContentExcel(id=1, col_name="עמודה 1", sheet_name=VIEW3_NAME, cell_value="CHANGE"),
})

# Changing multiple cells at same time
multi_cell_change = AllChangeInCellContentExcels({
    ChangeInCellContentExcel(id=1, col_name="col5", sheet_name=VIEW1_NAME, cell_value="CHANGE"),
    ChangeInCellContentExcel(id=1, col_name="עמודה 1", sheet_name=VIEW3_NAME, cell_value="CHANGE"),
})

# Changing to Hebrew
hebrew_change = AllChangeInCellContentExcels({
    ChangeInCellContentExcel(id=1, col_name="עמודה 1", sheet_name=VIEW3_NAME, cell_value="שינוי"),
})

# Changing to blank (deleting a cell)
blank_change = AllChangeInCellContentExcels({
    ChangeInCellContentExcel(id=1, col_name="עמודה 1", sheet_name=VIEW3_NAME, cell_value=""),
})

# Changing from blank to "CHANGE"
from_blank_to_value = AllChangeInCellContentExcels({
    ChangeInCellContentExcel(id=4, col_name="col5", sheet_name=VIEW1_NAME, cell_value="CHANGE"),
})

# Extra spaces in cell — should be consistent and return success
extra_spaces_in_cell = AllChangeInCellContentExcels({
    ChangeInCellContentExcel(id=1, col_name="עמודה 1", sheet_name=VIEW1_NAME, cell_value="        CHANGE          "),
    ChangeInCellContentExcel(id=1, col_name="עמודה 1", sheet_name=VIEW2_NAME, cell_value="CHANGE"),
})

# Inconsistent changes — 409 conflict
inconsistent_conflict_1 = AllChangeInCellContentExcels({
    ChangeInCellContentExcel(id=1, col_name="עמודה 1", sheet_name=VIEW1_NAME, cell_value="CHANGE"),
    ChangeInCellContentExcel(id=1, col_name="עמודה 1", sheet_name=VIEW3_NAME, cell_value="שינוי"),
})

# Inconsistent changes — 409 conflict + change everywhere
inconsistent_conflict_everywhere = AllChangeInCellContentExcels({
    ChangeInCellContentExcel(id=1, col_name="עמודה 1", sheet_name=VIEW1_NAME, cell_value="CHANGE"),
    ChangeInCellContentExcel(id=1, col_name="עמודה 1", sheet_name=VIEW2_NAME, cell_value="CHANGE"),
    ChangeInCellContentExcel(id=1, col_name="עמודה 1", sheet_name=VIEW3_NAME, cell_value="שינוי"),
})

# Inconsistent changes — 409 conflict + change everywhere + change to blank
inconsistent_conflict_blank = AllChangeInCellContentExcels({
    ChangeInCellContentExcel(id=1, col_name="עמודה 1", sheet_name=VIEW1_NAME, cell_value="CHANGE"),
    ChangeInCellContentExcel(id=1, col_name="עמודה 1", sheet_name=VIEW2_NAME, cell_value="CHANGE"),
    ChangeInCellContentExcel(id=1, col_name="עמודה 1", sheet_name=VIEW3_NAME, cell_value=""),
})

# Inconsistent changes — 409 conflict + different cells
inconsistent_conflict_different_cells = AllChangeInCellContentExcels({
    ChangeInCellContentExcel(id=4, col_name="col5", sheet_name=VIEW1_NAME, cell_value="CHANGE"),
    ChangeInCellContentExcel(id=4, col_name="col5", sheet_name=VIEW3_NAME, cell_value="CHANGE2"),
})

changes_in_cell_content = [
    simple_no_change,
    simple_single_cell_change,
    multi_sheet_same_file_change,
    multi_sheet_same_file_change_duplicate,  
    change_everywhere,
    multi_cell_change,
    hebrew_change,
    blank_change,
    from_blank_to_value,
    extra_spaces_in_cell,
    inconsistent_conflict_1,
    inconsistent_conflict_everywhere,
    inconsistent_conflict_blank,
    inconsistent_conflict_different_cells,
]




update_and_remove_sheets_test_cases = [
    # --- Case 1: Remove one sheet, Copy one sheet ---
    (
        [SheetNameAndFileName("view1", "file1")],
        [SheetNameAndFileName("view2", "file1")]
    ),
    # --- Case 2: Copy sheet, then remove the original ---
    (
        [SheetNameAndFileName("view3", "file2")],
        [SheetNameAndFileName("view3", "file2")]
    ),
    # --- Case 3: Copy sheet in file1, and in file2 then remove all their originals ---
    (
        [
            SheetNameAndFileName("view1", "file1"), 
            SheetNameAndFileName("view3", "file2")
        ],
        [
            SheetNameAndFileName("view1", "file1"),
            SheetNameAndFileName("view2", "file1"),
            SheetNameAndFileName("view3", "file2"),
        ]
    ),
]





modify_sheet_cols_test_cases = [
    [],  # no cols :()
    ["supposed", "to", "fuck", "this", "up", "id"],  # id should be first
    ["col5", "עמודה 1", "col2", "id"],  # id should be first
    ["id", "wrong col", "another wrong col"],  # wrong column
    ["id", "col5", "עמודה 1", "col2", "extra col"],  # extra column
    ["   ", "col5", "עמודה 1", "col2"],  # blank column at start
    ["id", "", "col5", "עמודה 1", "col2"],  # blank column
    pytest.param(
        ["id", "col5", "עמודה 1", "col2", "", "", "   "], # empty string in end (should be no problem) vs empty string in middle (should fuck everythin up :O )
        marks=pytest.mark.xfail(reason="Trailing blank columns"),
    ),
]

modify_sheets_ids_test_cases = [
    [],  # no ids
    [6, 1, 4, 100],  # non-existing id in table
    [6, 1, 4, 2],  # non-existing id in sheet
    [6],  # missing ids
    ["", 6, 1, 4],  # empty row start
    ["  ", 6, 1, 4],  # empty row (whitespace) start
    [6, "", 1, 4],  # empty row middle
    [6, 1, "  ", 4],  # empty row (whitespace) middle
    [6, 1, 4, "string"],  # invalid id - string
    pytest.param(
        [6, 1, 4, ""],
        marks=pytest.mark.xfail(reason="Trailing blank/invalid ids"),
    ),
    pytest.param(
        [6, 1, 4, "", "", "    "],
        marks=pytest.mark.xfail(reason="Trailing blank/invalid ids"),
    ),
]