from typing import List, Optional, Any             # for type hints
from pandas import DataFrame                      # for the type of `excel_df`
from psycopg import sql                          # used in `fill()` for SQL formatting
from fn_to_excel_fn import file_name_to_excel_file_name
from reformat import reformat_df                  # used in extract_df_from_excel_then_validate

from legal_excel import read_excel_with_errors, validate_excel_legal, validate_view_matches_sheet_perfectly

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
    # Attribute types reflecting DB schema:
    name: str
    col_names: List[str]
    ids: List[int]
    file_name: str
    file_version_dir: str
    excel_file_name: str
    excel_df: DataFrame

    @classmethod
    def create(
        cls,
        name: str,
        col_names: Optional[List[str]] = None,
        ids: Optional[List[int]] = None,
        file_name: Optional[str] = None,
        file_version_dir: Optional[str] = None,
    ) -> "ViewInfo":  #alternative when i just want to set stuff. no fill in this constructor 

        obj = cls(name=name)
        obj.col_names = col_names or []
        obj.ids = ids or []
        obj.file_name = file_name or ""
        obj.file_version_dir = file_version_dir or ""
        return obj

    def __init__(self, name: str, what_to_fill: 'WhatToFill' = None, cur: Optional[Any] = None, file_version_dir: Optional[str] = None):
        self.name = name

        if cur is not None:
            if what_to_fill == None:
                raise Exception("You passed in cursor meaning you want to fill something. so what_to_fill cant be null")
            self.fill(cur, what_to_fill)

        if file_version_dir is not None:
            self.set_file_version_dir(file_version_dir)

    def fill(self, cur, what_to_fill: 'WhatToFill'):
        columns = what_to_fill.as_list()
        if not columns:
            return

        query = sql.SQL(
            "SELECT {fields} FROM views WHERE name = %s"
        ).format(
            fields=sql.SQL(", ").join(sql.Identifier(col) for col in columns)
        )

        cur.execute(query, (self.name,))
        row = cur.fetchone()._asdict()

        for key, value in row.items():
            setattr(self, key, value)

    def set_file_version_dir(self, file_version_dir):
        self.file_version_dir = file_version_dir
        self.excel_file_name = file_name_to_excel_file_name(self.file_name, file_version_dir)

    def extract_df_from_excel_then_validate(self, cur):
        
        self.excel_df = reformat_df(
            read_excel_with_errors(self.excel_file_name, sheet_name=self.name, dtype=str)
        )
        validate_excel_legal(self.excel_df)
        validate_view_matches_sheet_perfectly(cur, self)



