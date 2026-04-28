from backend.modules.hospital.types.dto import HospitalMapDTO
from shared.models.hospital_year_model import Hospital_Year



def to_map_dto(hy: Hospital_Year, ik_number: int) -> HospitalMapDTO:
    return HospitalMapDTO(
        hospital_year_id=hy.id,
        hospital_id=hy.hospital_id,
        ik_number=ik_number,
        name=hy.name,
        year=hy.year,
        latitude=hy.latitude,
        longitude=hy.longitude,
        town=hy.town,
        state=hy.state,
    )

