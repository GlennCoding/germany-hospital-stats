from pydantic import BaseModel, ConfigDict, field_validator


class Prozedur(BaseModel):
    model_config = ConfigDict(frozen=True)
    OPS_301: str
    Anzahl: str | None = None
    Anzahl_Datenschutz: str | None = None


class VerpflichtendeAngabe(BaseModel):
    model_config = ConfigDict(frozen=True)
    Prozedur: list[Prozedur]


class ProzedurenDTO(BaseModel):
    model_config = ConfigDict(frozen=True)
    Verpflichtende_Angabe: VerpflichtendeAngabe | None = None


class EmptyProzedurenDTO(BaseModel):
    model_config = ConfigDict(frozen=True)
    Keine_Erbracht: str | None = None