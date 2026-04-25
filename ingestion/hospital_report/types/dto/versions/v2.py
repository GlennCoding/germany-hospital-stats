from pydantic import BaseModel, ConfigDict
from ingestion.hospital_report.types.dto.shared.kontakt import Hausanschrift as Hausanschrift_type, TelefonDTO
from ingestion.hospital_report.types.dto.shared.fallzahlen import FallzahlenDTO
from ingestion.hospital_report.types.dto.shared.fachabteilung import OrganisationseinheitenFachabteilungen


#year: 2012


class KontaktdatenV2(BaseModel):
    model_config = ConfigDict(frozen=True)
    Name: str | None = None
    IK: str
    Standortnummer: str | None = None
    Hausanschrift: Hausanschrift_type | None = None
    Telefon: TelefonDTO | None = None
    Email: str | None = None
    URL: str | None = None


class KrankenhausV2(BaseModel):
    model_config = ConfigDict(frozen=True)
    Kontaktdaten: KontaktdatenV2 | None = None


class QualitaetsberichtV2(BaseModel):
    model_config = ConfigDict(frozen=True)
    Krankenhaus: KrankenhausV2
    Organisationseinheiten_Fachabteilungen: OrganisationseinheitenFachabteilungen
    Anzahl_Betten: str | None = None
    Fallzahlen: FallzahlenDTO | None = None


class HospitalReportDTOV2(BaseModel):
    model_config = ConfigDict(frozen=True)
    Qualitaetsbericht: QualitaetsberichtV2
