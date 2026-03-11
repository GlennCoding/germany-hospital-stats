from pydantic import BaseModel, ConfigDict


class TelefonModel(BaseModel):
    model_config = ConfigDict(frozen=True)

    Vorwahl: str | None = None
    Rufnummer: str | None = None


class KontaktZugang(BaseModel):
    model_config = ConfigDict(frozen=True)

    Strasse: str
    Hausnummer: str
    Postleitzahl: str
    Ort: str
    URL_Zugang: str | None = None


class Krankenhauskontaktdaten(BaseModel):
    model_config = ConfigDict(frozen=True)

    Name: str
    IK: str
    Kontakt_Zugang: KontaktZugang
    Telefon: TelefonModel | None = None
    Email: str | None = None


class MehrereStandorte(BaseModel):
    model_config = ConfigDict(frozen=True)

    Krankenhauskontaktdaten: Krankenhauskontaktdaten


class Krankenhaus(BaseModel):
    model_config = ConfigDict(frozen=True)

    Mehrere_Standorte: MehrereStandorte


class Qualitaetsbericht(BaseModel):
    model_config = ConfigDict(frozen=True)

    Krankenhaus: Krankenhaus


class HospitalReportDTO(BaseModel):
    model_config = ConfigDict(frozen=True)

    Qualitaetsbericht: Qualitaetsbericht
