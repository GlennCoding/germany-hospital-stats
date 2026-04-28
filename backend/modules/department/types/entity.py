from pydantic import BaseModel


class DepartmentEntity(BaseModel):
    id: int
    hospital_id: int
    classification_number: int

    model_config = {"from_attributes": True}


class DepartmentYearEntity(BaseModel):
    id: int
    department_id: int
    name: str
    year: int
    inpatient_cases: int

    model_config = {"from_attributes": True}