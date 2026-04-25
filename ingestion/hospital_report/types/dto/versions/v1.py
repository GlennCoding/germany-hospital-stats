from pydantic import BaseModel, ConfigDict
from ingestion.hospital_report.types.dto.shared.kontakt import TelefonDTO, Hausanschrift as Hausanschrift_type
from ingestion.hospital_report.types.dto.shared.fallzahlen import FallzahlenDTO
from ingestion.hospital_report.types.dto.shared.fachabteilung import OrganisationseinheitenFachabteilungen


#years: 2008-2010


class KontaktdatenV1(BaseModel):
    model_config = ConfigDict(frozen=True)
    Hausanschrift: Hausanschrift_type | None = None
    Telefon: TelefonDTO | None = None
    Email: str | None = None
    URL: str | None = None

class InstitutionskennzeichenV1(BaseModel):
    model_config = ConfigDict(frozen=True)
    IK: str | list[str]

class QualitaetsberichtV1(BaseModel):
    model_config = ConfigDict(frozen=True)
    Krankenhaus_Name: str | None = None
    Kontaktdaten: KontaktdatenV1 | None = None
    Institutionskennzeichen: InstitutionskennzeichenV1
    Organisationseinheiten_Fachabteilungen: OrganisationseinheitenFachabteilungen
    Anzahl_Betten: str | None = None
    Fallzahlen: FallzahlenDTO | None = None


class HospitalReportDTOV1(BaseModel):
    model_config = ConfigDict(frozen=True)
    Qualitaetsbericht: QualitaetsberichtV1