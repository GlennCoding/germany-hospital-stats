from pydantic import BaseModel
from typing import Optional


class HospitalEntity(BaseModel):
    id: int
    ik_number: int

    model_config = {"from_attributes": True}


class HospitalYearEntity(BaseModel):
    id: int
    hospital_id: int
    name: str
    year: int
    street: str
    house_number: str
    postal_code: str
    town: str
    phone_number: str
    website_url: Optional[str]
    email: str
    bed_count: int
    inpatient_cases: int
    partial_inpatient_cases: int
    outpatient_cases: int
    latitude: float
    longitude: float
    state: Optional[str]

    model_config = {"from_attributes": True}