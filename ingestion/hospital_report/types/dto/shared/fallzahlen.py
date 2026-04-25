from pydantic import BaseModel, ConfigDict, field_validator


class AmbulanteFallzahlDTO(BaseModel):
    model_config = ConfigDict(frozen=True)
    Fallzahl: str | None = None


class AmbulanteFallzahlenDTO(BaseModel):
    model_config = ConfigDict(frozen=True)
    Ambulante_Fallzahl: AmbulanteFallzahlDTO | list[AmbulanteFallzahlDTO] | None = None

    @field_validator("Ambulante_Fallzahl", mode="before")
    @classmethod
    def normalize_ambulante_fallzahl(cls, v):
        if isinstance(v, dict):
            return [v]
        return v



class FallzahlenDTO(BaseModel):
    model_config = ConfigDict(frozen=True)
    Vollstationaere_Fallzahl: str | None = None
    Teilstationaere_Fallzahl: str | None = None
    Ambulante_Fallzahl: str | None = None          # 2014+
    Ambulante_Fallzahlen: AmbulanteFallzahlenDTO | None = None  # 2008



class FallzahlenOEDTO(BaseModel):
    model_config = ConfigDict(frozen=True)
    Vollstationaere_Fallzahl: str | None = None
    Teilstationaere_Fallzahl: str | None = None