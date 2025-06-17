from dataclasses import dataclass
from collections import defaultdict
from typing import Set, Tuple, DefaultDict
from fastapi import status


@dataclass(frozen=True)
class ChangeFromDefaultExcel:
    # Represents a single change in an Excel sheet
    id: int              # Unique identifier for the row or record
    col_name: str        # Name of the column where the change occurred
    sheet_name: str      # Name of the Excel sheet where the change occurred
    cell_value: str      # The new or changed value in the cell


class AllChangesFromDefaultExcels:
    def __init__(self, changes: Set[ChangeFromDefaultExcel]):
        # Stores changes grouped by (id, col_name)
        # Each entry maps to a set of (sheet_name, cell_value) tuples
        self.val: DefaultDict[Tuple[int, str], Set[Tuple[str, str]]] = defaultdict(set)
        
        # Populate the defaultdict with provided changes
        for c in changes:
            self.val[(c.id, c.col_name)].add((c.sheet_name, c.cell_value))

    def items(self):
        # Return view of all grouped changes
        return self.val.items()
    
    def keys(self):
        # Return view of all keys (id, col_name) in the changes dictionary
        return self.val.keys()

from reformat import reformat_spaces_string
import copy
class ExpectedChangesInExcelsAfterUpdateDB:

    def __init__(self, changes: AllChangesFromDefaultExcels):
        # Initialize error flag as None (no error)
        self.error = None
        self.changes = None

        changes_without_spaces = self.remove_extra_spaces_from_start_end_changes(changes)

        # Check each group of changes for consistency
        # Specifically, all changes for the same (id, col_name) must have the same sheet_name
        for _, set_of_sheet_names_and_cell_values in changes_without_spaces.items():
            if not self._check_consistent(set_of_sheet_names_and_cell_values):
                # Set error code if inconsistent and stop further processing
                self.error = status.HTTP_409_CONFLICT
                return
            
        # If no inconsistencies, save
        self.changes = set( (id_and_col_name[0],id_and_col_name[1]
        , next(iter(set_of_sheet_names_and_cell_values))[1] )
        # the cell value of any element of set_of_sheet_names_and_cell_values
        #- doesnt matter which because consistent

        for id_and_col_name, set_of_sheet_names_and_cell_values in changes_without_spaces.items() )

    @staticmethod #UGLY AS SHIT :(
    def remove_extra_spaces_from_start_end_changes(changes: AllChangesFromDefaultExcels):
        res = copy.deepcopy(changes)
        for key , set_of_sheet_names_and_cell_values in changes.items():
            res.val[key] = [ (sheet_name, reformat_spaces_string(cell_value)) for (sheet_name, cell_value) in set_of_sheet_names_and_cell_values ]

        return res

    @staticmethod
    def _check_consistent(set_of_sheet_names_and_cell_values: Set[Tuple[str, str]]) -> bool:
        """
        Check that all sheet_name values are the same in the given set.
        Returns True if:
          - The set is empty, or
          - All sheet_names in the set are identical
        """

        # Extract all cell_values from the tuples
        cell_values = {cell_value for sheet_name, cell_value in set_of_sheet_names_and_cell_values}

        # True if exactly one unique cell_value, else False
        return len(cell_values) == 1