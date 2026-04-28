from backend.modules.hospital.types.dto import HospitalYearDTO
from shared.models.hospital_year_model import Hospital_Year


def to_year_dto(hy:Hospital_Year, ik_number: int) -> HospitalYearDTO:
    return HospitalYearDTO(
        id=hy.id,
        hospital_id=hy.hospital_id,
        ik_number=ik_number,
        name=hy.name,
        year=hy.year,
        street=hy.street,
        house_number=hy.house_number,
        postal_code=hy.postal_code,
        town=hy.town,
        state=hy.state,
        phone_number=hy.phone_number,
        website_url=hy.website_url,
        email=hy.email,
        bed_count=hy.bed_count,
        inpatient_cases=hy.inpatient_cases,
        partial_inpatient_cases=hy.partial_inpatient_cases,
        outpatient_cases=hy.outpatient_cases,
        latitude=hy.latitude,
        longitude=hy.longitude,
    )