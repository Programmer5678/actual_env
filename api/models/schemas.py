
from pydantic import BaseModel
from typing import Any, List, Optional
from backend.db.change_ids_excel_table_result_class import ChangeIdsExcelTableResult
from raw_to_sql_safe_str import decode_sql_safe, encode_to_sql_safe


class RunSQLQueryRequest(BaseModel):
    query: str


class RunSQLQueryResponse(BaseModel):
    rows: Optional[List[Any]] = None
    headers: Optional[List[str]] = None
    error_msg: Optional[str] = None










class UpdateIdsSheet(BaseModel):
    ids: List[int]
    view_name: str

    @staticmethod
    # check if any id changes contain duplicates
    def does_contain_duplicates(ids_changes : List["UpdateIdsSheet"] ) -> bool :
        for c in ids_changes:
            if len(set(c.ids) ) < len(c.ids): #contains dups
                return True 

        return False
    


class ChangeIdsResponse(BaseModel):
    updated_ids_info: List[ChangeIdsExcelTableResult]
    detail : str

    @classmethod
    def constructor(cls, updated_ids_info: List[ChangeIdsExcelTableResult]):
        detail = "\n".join( el.make_detail_string() for el in updated_ids_info)
        return cls(updated_ids_info=updated_ids_info, detail=detail)

    def get_file_names(self):
        return set( u.file_name for u in self.updated_ids_info )



# class SchemaResponse(BaseModel):
#     up 


