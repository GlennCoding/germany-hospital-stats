from pydantic import BaseModel
from typing import Optional


class DiagnosisDTO(BaseModel):
    id: int
    icd_code: str
    terms: list[str]

    model_config = {"from_attributes": True}


class DiagnosisSearchResultDTO(BaseModel):
    icd_code: str
    term: str