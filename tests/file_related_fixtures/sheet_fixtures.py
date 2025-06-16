import pytest
from typing import List
from pandas import DataFrame
import copy
from view_info import ViewInfo 




#takes in a ViewInfo(so name of view, ids, col_names) and a table df 
#--> extract df of view(not from table sql from the table_df fixture!)
def extract_view_df_from_table_df(view: ViewInfo, table_df: DataFrame):
    return table_df[table_df['id'].isin(view.ids)][view.col_names]



from tests.changes_from_default_excels import ExpectedChangesInExcelsAfterUpdateDB, AllChangesFromDefaultExcels
class Sheet:
    # 
    def get_file_sheet_belongs_to(self):
        res = self.view_info.file_name
        if not res:
            raise Exception("sheet {self.view_info.name} doesnt belong to file! use set_file_sheet_belongs_to!")
        return res

    #set the file which sheet belongs to 
    def set_file_sheet_belongs_to(self, file_name):
        self.view_info.file_name = file_name

    def __init__(self, view_info, table_df):
        self.view_info = view_info
        self.sheet_df = extract_view_df_from_table_df(view=view_info, table_df=table_df)

    def implement_changes(self, changes : ExpectedChangesInExcelsAfterUpdateDB):

        for (id, col_name, cell_value) in changes.changes:
            if col_name in self.sheet_df.columns:
                self.sheet_df.loc[self.sheet_df['id'] == id, col_name] = cell_value



#the following fixtures contain not just the view infos according to viewX fixtures but also the dfs
# according to the mytb fixture, making changes in mytb visible immediately here
#these views with df are meant to be 'perfect' as they rely on the mytb_df so the fixtures match 1 to 1 with the table...
#if we want evils - we need evil_sheet_view1_no_file_attached not to rely on mytb_df for example. OR to rely on view with df AND then 'sin'
# and change the view with df thus the fixtures no longer correspond to table and we can make changes and even evil changes hehe :)
@pytest.fixture
def sheet_view1_no_file_attached(view1, mytb_df):
    return Sheet(view1, mytb_df)

@pytest.fixture
def sheet_view2_no_file_attached(view2, mytb_df):
    return Sheet(view2, mytb_df)

@pytest.fixture
def sheet_view3_no_file_attached(view3, mytb_df):
    return Sheet(view3, mytb_df)

@pytest.fixture
def sheet_view4_no_file_attached(view4, mytb_df):
    return Sheet(view4, mytb_df)


#function used to "attach" fixtures like view*_with_df to a file 
# this makes the fixtures super modular so we can attach and view to any any df --> view_with_df then attach to any file 
# view with df attached to file!
def attach_file_to_sheet(obj: Sheet, file_name):
    res = copy.deepcopy(obj)
    res.set_file_sheet_belongs_to(file_name)
    return res


#fixture for view1 with file1 attached to be used by fixture creating file1
@pytest.fixture
def sheet_view1_file1(sheet_view1_no_file_attached, file1_name):
    return attach_file_to_sheet(sheet_view1_no_file_attached, file1_name)

@pytest.fixture
def sheet_view2_file1(sheet_view2_no_file_attached, file1_name):
    return attach_file_to_sheet(sheet_view2_no_file_attached, file1_name)

@pytest.fixture
def sheet_view3_file2(sheet_view3_no_file_attached, file2_name):
    return attach_file_to_sheet(sheet_view3_no_file_attached, file2_name)

@pytest.fixture
def sheet_view4_file3(sheet_view4_no_file_attached, file3_name):
    return attach_file_to_sheet(sheet_view4_no_file_attached, file3_name)




@pytest.fixture
def sheet_view1_no_file_attached_change_1_5(sheet_view1_no_file_attached):
    res = copy.deepcopy(sheet_view1_no_file_attached)
    res.sheet_df.loc[ res.sheet_df['id'] == 1, 'col5' ] = 'CHANGE'
    return res


from collections import defaultdict
from tests.changes_from_default_excels import ExpectedChangesInExcelsAfterUpdateDB

class ExcelSheetBundle:
    # Maps file names (str) to a list of Sheet objects from that file
    files_dict: dict[str, List[Sheet]]

    def __init__(self, all_sheets: List[Sheet]):
        # defaultdict creates an empty list for any new key automatically
        self.files_dict = defaultdict(list)

        # Loop through each Sheet object and group them by the file they belong to
        for sheet in all_sheets:
            file_name = sheet.get_file_sheet_belongs_to()
            self.files_dict[file_name].append(sheet)

    def get_all_file_names(self):
        # Access the instance variable via self
        return self.files_dict.keys()
    
    def get_all_sheets(self):
        # Flatten all lists of Sheet objects into one big list
        return [item for sublist in self.files_dict.values() for item in sublist]

    def get_sheets_of_file(self, file_name):
        return self.files_dict[file_name]

    def get_sheet_(self, sheet_name):
        # Filter sheets that match the given name
        matching_sheets = [
            sheet for sheet in self.get_all_sheets()
            if sheet.view_info.name == sheet_name
        ]

        # Ensure exactly one match is found
        if len(matching_sheets) != 1:
            raise Exception(
                f"There should be exactly one sheet named '{sheet_name}', "
                f"but found {len(matching_sheets)}"
            )

        return matching_sheets[0]

    def get_sheet(self, file_name, sheet_name):
        """
        Returns the unique sheet with the given name from the specified file.

        Args:
            file_name (str): The name of the file to search within.
            sheet_name (str): The name of the sheet to find.

        Returns:
            Sheet: The single matching Sheet object.

        Raises:
            Exception: If zero or multiple matching sheets are found.
        """

        # Filter sheets in the given file to those matching the desired sheet name
        matching_sheets = [
            sheet for sheet in self.get_sheets_of_file(file_name)
            if sheet.view_info.name == sheet_name
        ]

        # Ensure exactly one match is found
        if len(matching_sheets) != 1:
            raise Exception(
                f"There should be exactly one sheet named '{sheet_name}' in file '{file_name}', "
                f"but found {len(matching_sheets)}"
            )

        # Return the single matching sheet
        return matching_sheets[0]

    def implement_changes(self, changes : ExpectedChangesInExcelsAfterUpdateDB):
        if changes.error:
            raise Exception("should not pass into this function an object with errors!")

        for sheet in self.get_all_sheets():
            sheet.implement_changes( changes )

    def implement_changes_from_default_excel(self, changes : AllChangesFromDefaultExcels):
        for (id, col_name), sheet_name_and_cell_value_set in changes.items():
            for (sheet_name, cell_value) in sheet_name_and_cell_value_set:
                sheet_df = self.get_sheet_(sheet_name).sheet_df
                sheet_df.loc[ sheet_df['id'] == id , col_name ] = cell_value
 


@pytest.fixture
def all_sheets_fixture(sheet_view1_file1, sheet_view2_file1, sheet_view3_file2, sheet_view4_file3):
    return ExcelSheetBundle( [sheet_view1_file1, sheet_view2_file1, sheet_view3_file2, sheet_view4_file3] )



