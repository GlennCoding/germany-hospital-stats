from pydantic import BaseModel, ConfigDict, field_validator



class TelefonDTO(BaseModel):
    model_config = ConfigDict(frozen=True)
    Vorwahl: str | None = None
    Rufnummer: str | None = None


class Hausanschrift(BaseModel):
    model_config = ConfigDict(frozen=True)
    Strasse: str | None = None
    Hausnummer: str | None = None
    Postleitzahl: str | None = None
    Ort: str | None = None


class KontaktZugang(BaseModel):
    model_config = ConfigDict(frozen=True)
    Strasse: str | None = None
    Hausnummer: str | None = None
    Postleitzahl: str | None = None
    Ort: str | None = None
    URL_Zugang: str | None = None

class KontaktPersonLang(BaseModel):
    model_config = ConfigDict(frozen=True)
    Telefon: TelefonDTO | None = None
    Email: str | None = None


class AerztlicheLeitung(BaseModel):
    model_config = ConfigDict(frozen=True)
    Kontakt_Person_lang: KontaktPersonLang | None = None