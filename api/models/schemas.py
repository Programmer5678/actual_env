
from pydantic import BaseModel
from typing import List

class ChangeIdsSheet(BaseModel):
    ids: List[int]
    view_name: str

class HandleIdsResponse(BaseModel):
    detail : str