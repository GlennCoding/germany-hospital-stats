from pydantic import BaseModel
from typing import Optional


class HospitalMapDTO(BaseModel):
    """Schlankes DTO nur für die Map-Ansicht."""
    hospital_year_id: int
    hospital_id: int
    ik_number: int
    name: str
    year: int
    latitude: float
    longitude: float
    town: str
    state: Optional[str]


class HospitalDetailDTO(BaseModel):
    """Einzelnes Hospital mit ik_number."""
    id: int
    ik_number: int


class HospitalYearDTO(BaseModel):
    """Vollständiger Jahres-Snapshot."""
    id: int
    hospital_id: int
    ik_number: int
    name: str
    year: int
    street: str
    house_number: str
    postal_code: str
    town: str
    state: Optional[str]
    phone_number: str
    website_url: Optional[str]
    email: str
    bed_count: int
    inpatient_cases: int
    partial_inpatient_cases: int
    outpatient_cases: int
    latitude: float
    longitude: float


class TrendPointDTO(BaseModel):
    year: int
    bed_count: int
    inpatient_cases: int
    partial_inpatient_cases: int
    outpatient_cases: int


class NearestHospitalDTO(BaseModel):
    hospital_year_id: int
    hospital_id: int
    ik_number: int
    name: str
    year: int
    latitude: float
    longitude: float
    town: str
    state: Optional[str]
    distance_m: float


class RadiusResultDTO(BaseModel):
    total: int
    lat: float
    lon: float
    radius_km: float
    results: list[NearestHospitalDTO]