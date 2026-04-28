from pydantic import BaseModel
from typing import Optional


class HospitalMapDTO(BaseModel):
    """DTO for map rendering"""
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
    """Single Hospital"""
    id: int
    ik_number: int


class HospitalYearDTO(BaseModel):
    """Hospital year snapshot"""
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
    """Hospital Year Data"""
    year: int
    bed_count: int
    inpatient_cases: int
    partial_inpatient_cases: int
    outpatient_cases: int


class NearestHospitalDTO(BaseModel):
    """Gets returned from Geo query"""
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
    """All hospitals in given radius"""
    total: int
    lat: float
    lon: float
    radius_km: float
    results: list[NearestHospitalDTO]