from ingestion.types.entities import HospitalEntity
from ingestion.types.source_models import Qualitaetsbericht
from shared.models.hospital_model import Hospital
from shared.models.hospital_year_model import Hospital_Year


def map_to_hospitals(bericht: Qualitaetsbericht, year: int) -> list[HospitalEntity]:
    hospitals = []
    for kontakt in bericht.Krankenhaus.Mehrere_Standorte.Krankenhauskontaktdaten:
        phone = None
        if kontakt.Telefon:
            phone = f"{kontakt.Telefon.Vorwahl}{kontakt.Telefon.Rufnummer}"

        hospitals.append(
            HospitalEntity(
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
        )
    return hospitals


def map_to_db_models(hospital: HospitalEntity) -> tuple[Hospital, Hospital_Year]:
    hospital_model = HospitalEntity(
        ik=hospital.ik,
        name=hospital.name,
        street=hospital.street,
        house_number=hospital.house_number,
        postal_code=hospital.postal_code,
        town=hospital.town,
        phone_number=hospital.phone_number,
        website_url=hospital.website_url,
        email=hospital.email,
    )
    hospital_year_model = Hospital_Year(
        ik=hospital.ik,
        year=hospital.year,
    )
    return hospital_model, hospital_year_model
