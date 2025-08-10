from raw_to_sql_safe_str import decode_sql_safe, encode_to_sql_safe
from tests.changes_in_cell_content_excels import ExpectedChangesInCellContentAfterUpdateDB, AllChangeInCellContentExcels
from collections import defaultdict
from typing import List
from backend.view_info import ViewInfo
import pandas as pd

from backend.df.df_helpers import add_empty_rows_for_new_ids, filter_df_ids, add_empty_cols_for_new_cols
# , df_reverse_row_order, df_reverse_col_order

# takes in a ViewInfo(so name of view, ids, col_names) and a table df 
# --> extract df of view(not from table sql from the table_df fixture!)
def extract_view_df_from_table_df(view: ViewInfo, table_df):

    # set the index to id so i can use view.ids to index the rows, then reset and fitler columns as well :)
    return table_df.set_index('id').loc[view.ids].reset_index()[view.col_names]


class Sheet:

    def __init__(self, view_info : ViewInfo, table_df):
        self.view_info = view_info
        self.table_df = table_df
        self.extract_sheet_df_from_table_df()

    def extract_sheet_df_from_table_df(self ):
        self.sheet_df = extract_view_df_from_table_df(view=self.view_info, table_df=self.table_df)
        #extract from the table_df the sheet_df based on view_info.ids, view_info.col_names

    # reverse row order
    def reverse_row_order(self): 
        self.view_info.ids.reverse() 
        self.extract_sheet_df_from_table_df()

    # reverse col order except the id column(first column)
    def reverse_col_order_except_first(self):
        self.view_info.col_names = self.view_info.col_names[:1] + self.view_info.col_names[:0:-1]
        self.extract_sheet_df_from_table_df()

    def set_name_decoded(self, decoded_name ):
        self.view_info.name = encode_to_sql_safe ( decoded_name )

    def get_name_decoded(self):
        return decode_sql_safe ( self.view_info.name )

    def get_file_sheet_belongs_to(self):
        res = self.view_info.file_name
        if not res:
            raise Exception("sheet {self.view_info.name} doesnt belong to file! use set_file_sheet_belongs_to!")
        return res

    #set the file which sheet belongs to 
    def set_file_sheet_belongs_to(self, file_name):
        self.view_info.file_name = file_name

    def implement_changes(self, changes : ExpectedChangesInCellContentAfterUpdateDB):

        for change in changes.changes:
            if change.col_name in self.sheet_df.columns:
                self.sheet_df.loc[self.sheet_df['id'] == change.id, change.col_name] = change.cell_value

    # for free use of sheet_df(unconstrained by table_df unlike
    # in the init function where sheet_df is extracted from table df) , we leave an option to diable the self.table_df. 
    def disable_table_df(self):
        self.table_df = "DISABLED"

    # "disregarding contents" because we disable the table df,
    # and the new ids dont have content from backend.db
    #in practice, all new ids are just empty rows(except the ids) so we should 
    #not call this function if we care about the contents of the sheet_df (not just the ids and column names)
    def change_ids_disregarding_content(self, ids):

        self.disable_table_df()
        self.sheet_df = add_empty_rows_for_new_ids(self.sheet_df, ids) # add the new ids --> empty row
        self.sheet_df = filter_df_ids( self.sheet_df, ids ) # filter the ids (so old ids thats arent in ids go )


    def change_cols_disregarding_content(self, col_names):
        self.sheet_df = add_empty_cols_for_new_cols( self.sheet_df , col_names )
        self.sheet_df = self.sheet_df[list(col_names)] # filter only the columns passed (so old columns thats arent in col_names go )

    def change_ids(self, ids : List[int]  ):

        self.view_info.set_ids(ids)
        self.extract_sheet_df_from_table_df()
    


class ExcelSheetBundle:
    # Maps file names (str) to a list of Sheet objects from that file
    files_dict: dict[str, List[Sheet]]


    # reverse col order of all sheets except the id column(first column)
    def reverse_col_order_except_first_all_sheets(self):
        for sheet in self.get_all_sheets():
            sheet.reverse_col_order_except_first()

    # reverse row order of all sheets
    def reverse_row_order_all_sheets(self):
        for sheet in self.get_all_sheets():
            sheet.reverse_row_order()

    # reverse the order of dictionary(currently used to test shuffling doesnt fuck the update_db calls )
    def reverse_file_order(self):
        self.files_dict = defaultdict(list, dict(reversed(list(self.files_dict.items()))))

    # reverse the sheet order of items of dict
    def reverse_sheet_order(self):
        for k in self.files_dict.keys():
            self.files_dict[k] = list(reversed(self.files_dict[k]))

    def total_shuffle(self):
        self.reverse_col_order_except_first_all_sheets()
        self.reverse_row_order_all_sheets()
        self.reverse_file_order()
        self.reverse_sheet_order()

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

    def _get_single_sheet(self, sheets: List[Sheet], sheet_name: str, file_name: str | None = None) -> Sheet:
        """
        Helper to find a unique sheet by name, optionally filtered by file name.

        Args:
            sheets (List[Sheet]): List of Sheet objects to search within.
            sheet_name (str): The sheet name to look for.
            file_name (str | None): Optional file name to restrict the search.

        Returns:
            Sheet: The unique matching Sheet object.

        Raises:
            Exception: If zero or multiple matches are found.
        """
        filtered_sheets = [
            sheet for sheet in sheets
            if sheet.get_name_decoded() == sheet_name and (file_name is None or sheet.get_file_sheet_belongs_to() == file_name)
        ]

        if len(filtered_sheets) != 1:
            file_part = f" in file '{file_name}'" if file_name else ""
            raise Exception(
                f"""There should be exactly one sheet named '{sheet_name}'{file_part}, but found {len(filtered_sheets)}. 
                These are all sheets:
                { [s.get_name_decoded() for s in self.get_all_sheets()] }"""
            )

        return filtered_sheets[0]

    def get_sheet_(self, sheet_name: str) -> Sheet:
        return self._get_single_sheet(self.get_all_sheets(), sheet_name)

    def get_sheet(self, file_name: str, sheet_name: str) -> Sheet:
        return self._get_single_sheet(self.get_sheets_of_file(file_name), sheet_name, file_name)

    def implement_changes(self, changes : ExpectedChangesInCellContentAfterUpdateDB):
        # Check that the changes object does not have any errors before proceeding.
        # This ensures data integrity and prevents applying invalid changes.
        if changes.error:
            raise Exception("should not pass into this function an object with errors!")

        # Iterate over every Sheet in the bundle and apply the given changes.
        # This applies changes across all sheets that may be affected by the update.
        for sheet in self.get_all_sheets():
            # Delegate the actual update logic to each Sheet's implement_changes method.
            # This encapsulates the logic and allows each sheet to apply changes to its DataFrame.
            sheet.implement_changes(changes)

    def implement_changes_in_cell_content_excel(self, changes : AllChangeInCellContentExcels):
        # Iterate over all changes indexed by (id, col_name) keys


        # for (id, col_name), sheet_name_and_cell_value_set in changes.items():
        #     for (sheet_name, cell_value) in sheet_name_and_cell_value_set:
        #         sheet_df = self.get_sheet_(sheet_name).sheet_df
        #         sheet_df.loc[sheet_df['id'] == id, col_name] = cell_value

        for change in changes.get_all_changes():

            # Retrieve the DataFrame for the specified sheet
            sheet_df = self.get_sheet_( change.sheet_name ).sheet_df
            
            # Update the DataFrame cell where 'id' equals id and column equals col_name
            sheet_df.loc[sheet_df['id'] == change.id, change.col_name] = change.cell_value

    def str_func_all_sheet_dfs(self):
        return "\n".join([str(x.sheet_df) for x in self.get_all_sheets() ]) 





    def remove_sheet(self, file_name, sheet_name):
        # Find the sheet object that matches the given file and sheet name
        sheet_to_remove = self.get_sheet(file_name, sheet_name)
        
        # Get the name of the sheet to remove (from its view_info)
        sheet_to_remove_name = sheet_to_remove.get_name_decoded()
        
        # Update the file's sheet list to exclude the one with the matching name
        self.files_dict[file_name] = [
            sheet for sheet in self.files_dict[file_name]
            if sheet.get_name_decoded() != sheet_to_remove_name
        ]

    def add_sheet(self, file_name, sheet: Sheet):
        # Add the given sheet to the list of sheets for the given file
        self.files_dict[file_name].append(sheet)



