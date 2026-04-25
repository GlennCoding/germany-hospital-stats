from pydantic import BaseModel, ConfigDict, field_validator


class HauptdiagnoseDTO(BaseModel):
    model_config = ConfigDict(frozen=True)
    ICD_10: str
    Fallzahl: str | None = None
    Fallzahl_Datenschutz: str | None = None




class HauptdiagnosenDTO(BaseModel):
    model_config = ConfigDict(frozen=True)
    Hauptdiagnose: list[HauptdiagnoseDTO] | None = None

    @field_validator("Hauptdiagnose", mode="before")
    @classmethod
    def normalize_hauptdiagnose(cls, v):
        if isinstance(v, dict): # if its a single object, wrap in array 
            return [v]
        return v
