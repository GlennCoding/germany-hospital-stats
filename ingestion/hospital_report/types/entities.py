from datetime import date

from pydantic import BaseModel, ConfigDict


class Diagnosis(BaseModel):
    model_config = ConfigDict(frozen=True)
    icd_code: str
    case_amount: int | None


class Procedure(BaseModel):
    model_config = ConfigDict(frozen=True)
    ops_code: str
    case_amount: int | None


class Department(BaseModel):
    model_config = ConfigDict(frozen=True)

    classification_number: str
    name: str
    diagnoses: list[Diagnosis]
    procedures: list[Procedure]


class HospitalReportEntity(BaseModel):
    model_config = ConfigDict(frozen=True)

    name: str
    ik: str
    year: int
    street: str
    house_number: str
    postal_code: str
    town: str
    phone_number: str
    website_url: str
    email: str
    departments: list[Department]
