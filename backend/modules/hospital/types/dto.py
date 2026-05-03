from pydantic import BaseModel
from typing import Optional


class HospitalMapDTO(BaseModel):
    """DTO for map rendering"""

    
    model_config = {"from_attributes": True}
    hospital_year_id: int
    hospital_id: int
    ik_number: int
    name: str
    year: int
    latitude: float
    longitude: float
    town: str
    state: Optional[str]


class TopCodeDTO(BaseModel):
    code: str
    term: Optional[str]
    total_cases: int


class HospitalDetailDTO(BaseModel):
    """Single Hospital"""


    model_config = {"from_attributes": True}
    id: int
    ik_number: int
    top_icd: list[TopCodeDTO] = []
    top_ops: list[TopCodeDTO] = []


class HospitalYearDTO(BaseModel):
    """Hospital year snapshot"""


    model_config = {"from_attributes": True}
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


    model_config = {"from_attributes": True}
    year: int
    bed_count: int
    inpatient_cases: int
    partial_inpatient_cases: int
    outpatient_cases: int


class NearestHospitalDTO(BaseModel):
    """Gets returned from Geo query"""


    model_config = {"from_attributes": True}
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


    model_config = {"from_attributes": True}
    total: int
    lat: float
    lon: float
    radius_km: float
    results: list[NearestHospitalDTO]