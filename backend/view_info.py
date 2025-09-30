from typing import List, Optional, Any             # for type hints
from pandas import DataFrame                      # for the type of `excel_df`
from psycopg import sql                          # used in `fill()` for SQL formatting
from backend.files.fn_to_excel_fn import file_name_to_excel_file_name
from backend.df.reformat_df import reformat_df                  # used in extract_df_from_excel_then_validate

<<<<<<< HEAD
from backend.files.legal_excel import read_excel_with_errors, validate_excel_legal, validate_view_metadata_matches_sheet_perfectly
=======
from backend.files.legal_excel import read_excel_with_errors, read_excel_with_errors_with_decode, validate_excel_legal, validate_view_metadata_matches_sheet_perfectly
from raw_to_sql_safe_str import decode_sql_safe, encode_to_sql_safe
>>>>>>> master

#This class represents which columns to fill in ViewInfo
# for example ids=True means on ViewInfo() --> will set view info objects ids = views.ids 
class WhatToFill:
    # Flags indicating which columns to retrieve from the DB
    col_names: bool
    ids: bool
    file_name: bool

    def __init__(self, col_names=False, ids=False, file_name=False):
        self.col_names = col_names
        self.ids = ids
        self.file_name = file_name

    def as_list(self):
        # Return list of column names where the flag is True
        return [k for k, v in self.__dict__.items() if v]



class ViewInfo:
    # Attributes represent information about a view (sheet):
    # - name: the view/sheet name
    # - col_names: list of column names in the view
    # - ids: list of relevant row IDs.
    # - file_name: the Excel file this view belongs to (base name)
    # - file_version_dir: directory containing versions of the Excel file
    # - excel_file_name: full path (file_version_dir + file_name) for the Excel
    # - excel_df: DataFrame of the view after reading from Excel
    name: str
    col_names: List[str]
    ids: List[int]
    file_name: str
    file_version_dir: str
    excel_file_name: str #full name 
    excel_df: DataFrame

    @classmethod
    def create_with_decoded_name(
        cls,
        decoded_name: str,
        decoded_col_names: Optional[List[str]] = None,
        ids: Optional[List[int]] = None,
        file_name: Optional[str] = None,
        file_version_dir: Optional[str] = None,
    ) -> "ViewInfo":
        """
        Creates a ViewInfo instance from a decoded name by encoding it first,
        then calling create() with the encoded name.
        """
        encoded_name = encode_to_sql_safe(decoded_name)
        return cls.create(
            name=encoded_name,
            col_names=[ encode_to_sql_safe(col) for col in decoded_col_names ],
            ids=ids,
            file_name=file_name,
            file_version_dir=file_version_dir,
        )

    @classmethod
    def create(
        cls,
        name: str,
        col_names: Optional[List[str]] = None,
        ids: Optional[List[int]] = None,
        file_name: Optional[str] = None,
        file_version_dir: Optional[str] = None,
    ) -> "ViewInfo":
        """
        Simple constructor — when you want to manually set attributes
        (does not fetch from backend.db, does not fill from Excel).
        """
        obj = cls(name=name)
        obj.col_names = col_names or []
        obj.ids = ids or []
        obj.file_name = file_name or ""
        obj.file_version_dir = file_version_dir or ""
        return obj

    def __init__(
        self,
        name: str,
        what_to_fill: 'WhatToFill' = None,
        cur: Optional[Any] = None,
        file_version_dir: Optional[str] = None
    ):
        """
        Constructor — used when you want to fill certain attributes from the views table.
        For example if WhatToFill(col_names) was passed in --> select col_names from views where name = name 
        --> set attribute col_names based on result.
        If a DB cursor is passed in (cur), you must also provide what_to_fill.
        """
        self.name = name

        if cur is not None:
            if what_to_fill is None:
                raise Exception(
                    "You passed in cursor meaning you want to fill something. "
                    "So what_to_fill can't be null"
                )
            self.fill(cur, what_to_fill)

        if file_version_dir is not None:
            self.set_file_version_dir(file_version_dir)

    def fill(self, cur, what_to_fill: 'WhatToFill'):

        """
        Fetches selected columns from the 'views' table for this view name,
        and fills attributes on the object.
        """
        columns = what_to_fill.as_list()
        if not columns:
            return
        
        print("This is it:")
        cur.execute("select * from views")
        print( cur.fetchall() )


        print("view in question: ", self.name)
        # exit(-1)


        query = sql.SQL(
            "SELECT {fields} FROM views WHERE name = %s"
        ).format(
            fields=sql.SQL(", ").join(sql.Identifier(col) for col in columns)
        )


        cur.execute(query, (self.name,))
        row = cur.fetchone()

        for key, value in row.items():
            setattr(self, key, value)

    def set_file_version_dir(self, file_version_dir):
        """
        Sets the directory where Excel versions are stored.
        Computes the full excel_file_name from the file_name and this directory.
        """
        self.file_version_dir = file_version_dir
        self.excel_file_name = file_name_to_excel_file_name(self.file_name, file_version_dir)

    def extract_df_from_excel_then_validate(self):
        """
        Reads the view sheet from the Excel file into a DataFrame,
        reformats it, and validates it:
        - checks that the Excel data is legal
        - checks that the view and Excel sheet match perfectly
        """
        
        self.excel_df = reformat_df(
            read_excel_with_errors(self.excel_file_name, dtype=str, decoded_sheet_name=self.name)
        )
        validate_excel_legal(self.excel_df)
        validate_view_metadata_matches_sheet_perfectly(self)

    def set_ids(self, ids : List[int]):
        self.ids = ids

    def set_col_names(self, col_names : List[str]):
        self.col_names = col_names



