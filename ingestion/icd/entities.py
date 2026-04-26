from pydantic import BaseModel, ConfigDict


class ICD_Term_Entity(BaseModel):
    model_config = ConfigDict(frozen=True)
    icd_code: str
    term: str
