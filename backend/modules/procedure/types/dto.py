from pydantic import BaseModel
from typing import Optional


class ProcedureDTO(BaseModel):
    id: int
    ops_code: str
    terms: list[str]

    model_config = {"from_attributes": True}


class ProcedureSearchResultDTO(BaseModel):
    ops_code: str
    term: str