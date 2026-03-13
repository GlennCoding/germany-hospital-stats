from datetime import date

from pydantic import BaseModel, ConfigDict


class HospitalReportEntity(BaseModel):
    model_config = ConfigDict(frozen=True)

    name: str
    ik: str
    year: date
    street: str
    house_number: str
    postal_code: str
    town: str
    phone_number: str
    website_url: str
    email: str
