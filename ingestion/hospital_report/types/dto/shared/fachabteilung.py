from pydantic import BaseModel, ConfigDict, field_validator
from ingestion.hospital_report.types.dto.shared.diagnosen import HauptdiagnosenDTO
from ingestion.hospital_report.types.dto.shared.prozeduren import ProzedurenDTO, EmptyProzedurenDTO
from ingestion.hospital_report.types.dto.shared.fallzahlen import FallzahlenOEDTO

class OrganisationseinheitFachabteilung(BaseModel):
    model_config = ConfigDict(frozen=True)
    Gliederungsnummer: str
    Name: str
    Prozeduren: ProzedurenDTO | EmptyProzedurenDTO | None = None
    Hauptdiagnosen: HauptdiagnosenDTO | None = None
    Fallzahlen_OE: FallzahlenOEDTO | None = None
    Stationaere_Fallzahl: str | None = None  # 2008
    Vollstationaere_Fallzahl: str | None = None      # 2010 – flach
    Teilstationaere_Fallzahl: str | None = None      # 2010 – flach


class OrganisationseinheitenFachabteilungen(BaseModel):
    model_config = ConfigDict(frozen=True)
    Organisationseinheit_Fachabteilung: list[OrganisationseinheitFachabteilung]

    @field_validator("Organisationseinheit_Fachabteilung", mode="before")
    @classmethod
    def normalize_fachabteilung(cls, v):
        if isinstance(v, dict): # if its a single object, wrap in array 
            return [v]
        return v
