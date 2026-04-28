from pydantic import BaseModel
from typing import Optional


class TopDiagnosisDTO(BaseModel):
    icd_code: str
    term: Optional[str]
    total_cases: int


class TopProcedureDTO(BaseModel):
    ops_code: str
    term: Optional[str]
    total_cases: int


class DepartmentYearDTO(BaseModel):
    """One department in a specific year with stats."""
    department_year_id: int
    department_id: int
    classification_number: int
    name: str
    year: int
    inpatient_cases: int
    top_diagnoses: list[TopDiagnosisDTO]
    top_procedures: list[TopProcedureDTO]


class DepartmentTrendPointDTO(BaseModel):
    year: int
    inpatient_cases: int