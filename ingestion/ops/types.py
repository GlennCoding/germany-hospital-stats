from pydantic import BaseModel, ConfigDict


class OPS_Term_Entity(BaseModel):
    model_config = ConfigDict(frozen=True)
    ops_code: str
    term: str
