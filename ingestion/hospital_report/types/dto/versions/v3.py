from pydantic import BaseModel, ConfigDict
from ingestion.hospital_report.types.dto.shared.kontakt import KontaktZugang, AerztlicheLeitung
from ingestion.hospital_report.types.dto.shared.fallzahlen import FallzahlenDTO
from ingestion.hospital_report.types.dto.shared.fachabteilung import OrganisationseinheitenFachabteilungen



#years: 2014-2016



class KontaktdatenV3(BaseModel):
    model_config = ConfigDict(frozen=True)
    Name: str | None = None
    IK: str
    IK_Weitere: str | list[str] | None = None
    Standortnummer: str | None = None
    Kontakt_Zugang: KontaktZugang | None = None
    Aerztliche_Leitung: AerztlicheLeitung | None = None  # neu


class KrankenhausV3(BaseModel):
    model_config = ConfigDict(frozen=True)
    Kontaktdaten: KontaktdatenV3 | None = None


class QualitaetsberichtV3(BaseModel):
    model_config = ConfigDict(frozen=True)
    Krankenhaus: KrankenhausV3
    Organisationseinheiten_Fachabteilungen: OrganisationseinheitenFachabteilungen
    Anzahl_Betten: str | None = None
    Fallzahlen: FallzahlenDTO | None = None


class HospitalReportDTOV3(BaseModel):
    model_config = ConfigDict(frozen=True)
    Qualitaetsbericht: QualitaetsberichtV3