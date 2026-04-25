from pydantic import BaseModel, ConfigDict
from ingestion.hospital_report.types.dto.shared.kontakt import KontaktZugang, AerztlicheLeitung
from ingestion.hospital_report.types.dto.shared.fachabteilung import OrganisationseinheitenFachabteilungen
from ingestion.hospital_report.types.dto.shared.fallzahlen import FallzahlenDTO


#year: 2018


class KrankenhauskontaktdatenV4(BaseModel):
    model_config = ConfigDict(frozen=True)
    Name: str | None = None
    IK: str
    IK_Weitere: str | list[str] | None = None
    Standortnummer: str | None = None
    Kontakt_Zugang: KontaktZugang | None = None
    Aerztliche_Leitung: AerztlicheLeitung | None = None  


class KrankenhausV4(BaseModel):
    model_config = ConfigDict(frozen=True)
    Krankenhauskontaktdaten: KrankenhauskontaktdatenV4 | None = None


class QualitaetsberichtV4(BaseModel):
    model_config = ConfigDict(frozen=True)
    Krankenhaus: KrankenhausV4
    Organisationseinheiten_Fachabteilungen: OrganisationseinheitenFachabteilungen
    Anzahl_Betten: str | None = None
    Fallzahlen: FallzahlenDTO | None = None


class HospitalReportDTOV4(BaseModel):
    model_config = ConfigDict(frozen=True)
    Qualitaetsbericht: QualitaetsberichtV4