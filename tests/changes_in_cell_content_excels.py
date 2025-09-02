from dataclasses import dataclass
from collections import defaultdict, namedtuple
from typing import Set, Tuple, DefaultDict
from fastapi import status
from backend.df.reformat_df import reformat_whitespaces_string
import copy


@dataclass(frozen=True)
class ChangeInCellContentExcel:
    # Represents a single change in an Excel sheet
    id: int              # Unique identifier for the row or record
    col_name: str        # Name of the column where the change occurred
    sheet_name: str      # Name of the Excel sheet where the change occurred
    cell_value: str      # The new or changed value in the cell




# Target cell = (id, col_name)
TargetCell = namedtuple('TargetCell', ['id', 'col_name'])

# Change value = (sheet_name, cell_value)
ChangeValue = namedtuple('ChangeValue', ['sheet_name', 'cell_value'])


class AllChangeInCellContentExcels:
    
    def __init__(self, changes: Set['ChangeInCellContentExcel']):

        # Stores changes grouped by TargetCell
        # Each entry maps to a set of ChangeValue 

        # --> for example we may have ChangeValue sheet_name = view1, cell_value=val1
        # and ChangeValue sheet_name = view2, cell_value=val2 (these are inconsistent changes
        # and will be handled by ExpectedChangesInCellContentAfterUpdateDB._check_consistent)
        # so both stored in val[ TargetCell(id=1, col_name="עמודה 1" for exampe) ] = 
        # { ChangeValue(sheet_name='view1', cell_value = 'val1'), ChangeValue(sheet_name='view2', cell_value = 'val2') }
        self.val: DefaultDict[TargetCell, Set[ChangeValue]] = defaultdict(set)
        
        # Populate the defaultdict with provided changes
        for c in changes:
            target = TargetCell(id=c.id, col_name=c.col_name)
            value = ChangeValue(sheet_name=c.sheet_name, cell_value=c.cell_value)
            self.val[target].add(value)

    def items(self):
        return self.val.items()
    
    def keys(self):
        return self.val.keys()

    #apply map (function func) in place to all the ChangeValues of the object
    def apply_map_in_place(self, func):
        for k in self.keys():
            print(f"\n\n\nbefore: {self.val[k]}\n\n\n")
            self.val[k] = set( func(x) for x in self.val[k] )
            print(f"\n\n\nafter: {self.val[k]}\n\n\n")
        

    #removes extra spaces from start and end for example cell value = " blah  " --> "blah"
    def remove_extra_spaces_from_start_end_changes(self):
        self.apply_map_in_place( 
            lambda change_value: ChangeValue(
                sheet_name=change_value.sheet_name,
                cell_value=reformat_whitespaces_string(change_value.cell_value)
            )
        )

    def get_all_changes(self):
        # Convert internal val dictionary back into a flat set of ChangeInCellContentExcel objects
        #
        # For each (TargetCell -> Set[ChangeValue]) in self.val:
        #   - TargetCell holds (id, col_name)
        #   - ChangeValue holds (sheet_name, cell_value)
        #
        # For each ChangeValue in the set for a given TargetCell,
        # produce a ChangeInCellContentExcel (flattening the grouped structure).
        #
        # Returns:
        #   A set of ChangeInCellContentExcel containing all changes

        return set(
            ChangeInCellContentExcel(
                target_cell.id,
                target_cell.col_name,
                change_val.sheet_name,
                change_val.cell_value
            )
            for target_cell, set_of_change_values in self.items()
            for change_val in set_of_change_values
        )


#in the ExpectedChangesInCellContentAfterUpdateDB class, changes arent per sheet. 
# any change is applied to all sheets. so we store sets of id, col_name and cell_value tuples as the expected changes
ExpectedChanges = namedtuple('ExpectedChanges', ['id', 'col_name', 'cell_value'])
class ExpectedChangesInCellContentAfterUpdateDB:

    @staticmethod
    def convert_allchanges_to_expectedchanges(changes: AllChangeInCellContentExcels):
        return set(  ExpectedChanges(id=s.id, col_name=s.col_name, cell_value=s.cell_value) for s in changes.get_all_changes() )


    def __init__(self, changes: AllChangeInCellContentExcels):
        # Initialize error flag as None (no error)
        self.error = None
        self.changes: Set[ExpectedChanges] = None

        
        print(f"before remove extra spaces: {changes.__dict__}\n" )

        changes_without_spaces = copy.deepcopy(changes)
        changes_without_spaces.remove_extra_spaces_from_start_end_changes()

        print(f"after remove extra spaces: {changes_without_spaces.__dict__}\n" )


        # Check each group of changes for consistency
        # Specifically, all changes for the same (id, col_name) must have the same sheet_name
        for _, set_of_sheet_names_and_cell_values in changes_without_spaces.items():
            if not self._check_consistent(set_of_sheet_names_and_cell_values):
                # Set error code if inconsistent and stop further processing
                self.error = status.HTTP_409_CONFLICT
                return

        self.changes = self.convert_allchanges_to_expectedchanges(changes_without_spaces)


    @staticmethod
    def _check_consistent(set_of_change_values: Set[ChangeValue]) -> bool:
        """
        Check that all cell_value values are the same in the given set.
        Returns True if:
        - The set is empty, or
        - All cell_values in the set are identical
        """
        # Extract all cell_values from the tuples
        cell_values = {change_val.cell_value for change_val in set_of_change_values}

        # True if exactly one unique cell_value, else False
        return len(cell_values) == 1







#The state of the applying cell content changes in update db test - 
# this calcluates all_sheets_after_implementing_changes, expected error, expected sheets after request
# basically this handles the entire state of a cell content test update db call 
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