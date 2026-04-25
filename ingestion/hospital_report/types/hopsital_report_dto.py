from pydantic import BaseModel, ConfigDict, field_validator


# ── Shared ────────────────────────────────────────────────────────────────────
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

class TelefonDTO(BaseModel):
    model_config = ConfigDict(frozen=True)
    Vorwahl: str | None = None
    Rufnummer: str | None = None


class HausanschriftV1(BaseModel):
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






# ── Prozeduren ────────────────────────────────────────────────────────────────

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


# ── Diagnosen ─────────────────────────────────────────────────────────────────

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


# ── Fachabteilungen ───────────────────────────────────────────────────────────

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











# ── V1: 2008 / 2010 ───────────────────────────────────────────────────────────

class KontaktdatenV1(BaseModel):
    model_config = ConfigDict(frozen=True)
    Hausanschrift: HausanschriftV1 | None = None
    Telefon: TelefonDTO | None = None
    Email: str | None = None
    URL: str | None = None


class InstitutionskennzeichenV1(BaseModel):
    model_config = ConfigDict(frozen=True)
    IK: str | list[str]


class QualitaetsberichtV1(BaseModel):
    model_config = ConfigDict(frozen=True)
    Krankenhaus_Name: str | None = None
    Kontaktdaten: KontaktdatenV1 | None = None
    Institutionskennzeichen: InstitutionskennzeichenV1
    Organisationseinheiten_Fachabteilungen: OrganisationseinheitenFachabteilungen
    Anzahl_Betten: str | None = None
    Fallzahlen: FallzahlenDTO | None = None



class HospitalReportDTOV1(BaseModel):
    model_config = ConfigDict(frozen=True)
    Qualitaetsbericht: QualitaetsberichtV1


# ── V2: 2012 — Kontaktdaten mit Hausanschrift ─────────────────────────────────

class KontaktdatenV2(BaseModel):
    model_config = ConfigDict(frozen=True)
    Name: str | None = None
    IK: str
    Standortnummer: str | None = None
    Hausanschrift: HausanschriftV1 | None = None
    Telefon: TelefonDTO | None = None
    Email: str | None = None
    URL: str | None = None


class KrankenhausV2(BaseModel):
    model_config = ConfigDict(frozen=True)
    Kontaktdaten: KontaktdatenV2 | None = None


class QualitaetsberichtV2(BaseModel):
    model_config = ConfigDict(frozen=True)
    Krankenhaus: KrankenhausV2
    Organisationseinheiten_Fachabteilungen: OrganisationseinheitenFachabteilungen
    Anzahl_Betten: str | None = None
    Fallzahlen: FallzahlenDTO | None = None


class HospitalReportDTOV2(BaseModel):
    model_config = ConfigDict(frozen=True)
    Qualitaetsbericht: QualitaetsberichtV2


# ── V3: 2014 – 2016 — Kontaktdaten mit Kontakt_Zugang ────────────────────────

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


# ── V4: 2018 — Krankenhauskontaktdaten direkt in Krankenhaus ─────────────────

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


# ── V5: 2020+ — Mehrere_Standorte ────────────────────────────────────────────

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
