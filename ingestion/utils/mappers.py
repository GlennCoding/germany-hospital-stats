from ingestion.types.entities import HospitalReportEntity
from ingestion.types.source_models import HospitalReportDTO
from shared.models.hospital_model import Hospital
from shared.models.hospital_year_model import Hospital_Year


def map_hospital_report_dto_to_entity(
    bericht: HospitalReportDTO, year: int
) -> HospitalReportEntity:
    kontakt = (
        bericht.Qualitaetsbericht.Krankenhaus.Mehrere_Standorte.Krankenhauskontaktdaten
    )
    phone = None
    if kontakt.Telefon:
        phone = f"{kontakt.Telefon.Vorwahl}{kontakt.Telefon.Rufnummer}"

    return HospitalReportEntity(
        name=kontakt.Name,
        ik=kontakt.IK,
        year=year,
        street=kontakt.Kontakt_Zugang.Strasse,
        house_number=kontakt.Kontakt_Zugang.Hausnummer,
        postal_code=kontakt.Kontakt_Zugang.Postleitzahl,
        town=kontakt.Kontakt_Zugang.Ort,
        phone_number=phone,
        website_url=kontakt.Kontakt_Zugang.URL_Zugang,
        email=kontakt.Email,
    )


def map_hospital_report_entity_to_db_models(
    hospital: HospitalReportEntity,
) -> tuple[Hospital, Hospital_Year]:
    hospital_model = Hospital(
        ik_number=hospital.ik,
    )
    hospital_year_model = Hospital_Year(
        hospital_id=hospital_model.id,
        year=hospital.year,
        name=hospital.name,
        street=hospital.street,
        house_number=hospital.house_number,
        postal_code=hospital.postal_code,
        town=hospital.town,
        phone_number=hospital.phone_number,
        website_url=hospital.website_url,
        email=hospital.email,
    )
    return hospital_model, hospital_year_model
