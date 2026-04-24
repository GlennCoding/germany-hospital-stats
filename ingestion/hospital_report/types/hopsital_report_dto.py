from pydantic import BaseModel, ConfigDict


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
    Keine_Erbracht : str | None = None


class HauptdiagnoseDTO(BaseModel):
    model_config = ConfigDict(frozen=True)

    ICD_10: str
    Fallzahl: str | None = None


class HauptdiagnosenDTO(BaseModel):
    model_config = ConfigDict(frozen=True)

    Hauptdiagnose: list[HauptdiagnoseDTO] | None = None


class EmptyHauptdiagnosenDTO(BaseModel):
    model_config = ConfigDict(frozen=True)

    Keine_Erbracht : str | None = None


class OrganisationseinheitFachabteilung(BaseModel):
    model_config = ConfigDict(frozen=True)

    Gliederungsnummer: str 
    Name: str 
    Prozeduren: ProzedurenDTO | EmptyProzedurenDTO
    Hauptdiagnosen: HauptdiagnosenDTO  | EmptyHauptdiagnosenDTO


class OrganisationseinheitenFachabteilungen(BaseModel):
    model_config = ConfigDict(frozen=True)

    Organisationseinheit_Fachabteilung: list[OrganisationseinheitFachabteilung]


class TelefonDTO(BaseModel):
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
    Telefon: TelefonDTO | None = None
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

    Organisationseinheiten_Fachabteilungen: OrganisationseinheitenFachabteilungen



class HospitalReportDTO(BaseModel):
    model_config = ConfigDict(frozen=True)

    Qualitaetsbericht: Qualitaetsbericht

