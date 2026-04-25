from pydantic import BaseModel, ConfigDict, field_validator
from ingestion.hospital_report.types.dto.shared.kontakt import KontaktZugang, TelefonDTO
from ingestion.hospital_report.types.dto.shared.fachabteilung import OrganisationseinheitenFachabteilungen
from ingestion.hospital_report.types.dto.shared.fallzahlen import FallzahlenDTO


#years: 2020-2024


class KrankenhauskontaktdatenV5(BaseModel):
    model_config = ConfigDict(frozen=True)
    Name: str
    IK: str
    Kontakt_Zugang: KontaktZugang
    Telefon: TelefonDTO | None = None
    Email: str | None = None

class EinStandort(BaseModel):
    model_config = ConfigDict(frozen=True)
    Krankenhauskontaktdaten: KrankenhauskontaktdatenV5


class MehrereStandorte(BaseModel):
    model_config = ConfigDict(frozen=True)
    Krankenhauskontaktdaten: KrankenhauskontaktdatenV5


class KrankenhausV5(BaseModel):
    model_config = ConfigDict(frozen=True)
    Mehrere_Standorte: MehrereStandorte | None = None
    Ein_Standort: EinStandort | None = None


class QualitaetsberichtV5(BaseModel):
    model_config = ConfigDict(frozen=True)
    Krankenhaus: KrankenhausV5
    Organisationseinheiten_Fachabteilungen: OrganisationseinheitenFachabteilungen
    Anzahl_Betten: str | None = None
    Fallzahlen: FallzahlenDTO | None = None


class HospitalReportDTOV5(BaseModel):
    model_config = ConfigDict(frozen=True)
    Qualitaetsbericht: QualitaetsberichtV5