from pydantic import BaseModel


class ICD_Term_Entity(BaseModel):
    term: str
    icd_code: str
