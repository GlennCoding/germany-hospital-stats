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


class StatsScopeDTO(BaseModel):
    """Stats for any scope — national, bundesland, town, radius, hospital."""
    year: int
    scope: str  # "national" | "bundesland" | "town" | "radius" | "hospital"

    # scope identifiers — only the relevant one is set
    bundesland: Optional[str] = None
    town: Optional[str] = None
    hospital_id: Optional[int] = None
    lat: Optional[float] = None
    lon: Optional[float] = None
    radius_km: Optional[float] = None

    # hospital aggregates
    hospital_count: int
    total_beds: Optional[int]
    avg_beds: float
    total_inpatient_cases: Optional[int]
    avg_inpatient_cases: float
    total_partial_inpatient_cases: Optional[int]
    total_outpatient_cases: Optional[int]
    avg_outpatient_cases: float

    # top diagnoses + procedures aggregated across all hospitals in scope
    top_diagnoses: list[TopDiagnosisDTO]
    top_procedures: list[TopProcedureDTO]


class BundeslandStatsDTO(BaseModel):
    """Stats for one bundesland — used in bundeslaender comparison."""
    bundesland: str
    year: int
    hospital_count: int
    total_beds: Optional[int]
    total_inpatient_cases: Optional[int]
    total_outpatient_cases: Optional[int]
    top_diagnoses: list[TopDiagnosisDTO]
    top_procedures: list[TopProcedureDTO]