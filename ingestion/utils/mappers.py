from ingestion.types.entities import HospitalReportEntity
from ingestion.types.source_models import HospitalReportDTO
from datetime import datetime

from shared.models.hospital_model import Hospital
from shared.models.hospital_year_model import Hospital_Year


def map_hospital_report_dto_to_entity(
    hospital_report: HospitalReportDTO, year: int
) -> HospitalReportEntity:
    h = (
        hospital_report.Qualitaetsbericht.Krankenhaus.Mehrere_Standorte.Krankenhauskontaktdaten
    )
    phone = None
    if h.Telefon:
        phone = f"{h.Telefon.Vorwahl}{h.Telefon.Rufnummer}"

    return HospitalReportEntity(
        name=h.Name,
        ik=h.IK,
        year=datetime(year, 1, 1),
        street=h.Kontakt_Zugang.Strasse,
        house_number=h.Kontakt_Zugang.Hausnummer,
        postal_code=h.Kontakt_Zugang.Postleitzahl,
        town=h.Kontakt_Zugang.Ort,
        phone_number=phone,
        website_url=h.Kontakt_Zugang.URL_Zugang,
        email=h.Email,
    )


def map_hospital_report_entity_to_db_models(
    h: HospitalReportEntity,
) -> tuple[Hospital, Hospital_Year]:
    hospital_model = Hospital(
        ik_number=h.ik,
    )
    hospital_year_model = Hospital_Year(
        hospital_id=hospital_model.id,
        year=h.year,
        name=h.name,
        street=h.street,
        house_number=h.house_number,
        postal_code=h.postal_code,
        town=h.town,
        phone_number=h.phone_number,
        website_url=h.website_url,
        email=h.email,
    )
    return hospital_model, hospital_year_model
