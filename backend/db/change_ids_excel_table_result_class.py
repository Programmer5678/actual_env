from dataclasses import dataclass
from typing import List

@dataclass
class ChangeIdsExcelTableResult:
    # List of integer IDs that were updated for the view
    ids: List[int]
    
    # Name of the view where the IDs were changed
    view_name: str
    
    # Name of the file associated with this view (e.g., Excel file name)
    file_name: str

    def make_detail_string(self) -> str:
        """
        Generate a human-readable summary string describing the change.

        Returns:
            A string message detailing which IDs were updated in which view and file.
        """
        return f"updated ids to {self.ids} in view {self.view_name} (file: {self.file_name})"
    

@dataclass
class ChangeColsExcelTableResult:

    # List of cols that were updated for the view
    cols: List[str]
    
    # Name of the view where the IDs were changed
    view_name: str
    
    # Name of the file associated with this view (e.g., Excel file name)
    file_name: str

    def make_detail_string(self) -> str:
        """
        Generate a human-readable summary string describing the change.

        Returns:
            A string message detailing which IDs were updated in which view and file.
        """
        return f"updated cols to {self.cols} in view {self.view_name} (file: {self.file_name})"