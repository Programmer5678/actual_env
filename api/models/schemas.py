
from pydantic import BaseModel
from typing import List
from change_ids_excel_table_result_class import ChangeIdsExcelTableResult

class ChangeIdsSheet(BaseModel):
    ids: List[int]
    view_name: str

class HandleIdsResponse(BaseModel):
    detail : str

class ChangeIdsResponse(BaseModel):
    updated_ids_info: List[ChangeIdsExcelTableResult]
    detail : str

    @classmethod
    def constructor(cls, updated_ids_info: List[ChangeIdsExcelTableResult]):
        detail = "\n".join( el.make_detail_string() for el in updated_ids_info)
        return cls(updated_ids_info=updated_ids_info, detail=detail)

    def get_file_names(self):
        return set( u.file_name for u in self.updated_ids_info )

