from __future__ import annotations
from typing import NamedTuple, Any

class Address(NamedTuple):
    street: str | None
    house_number: str | None
    postal_code: str | None
    town: str | None


def extract_address_from_dto(hospital_report_dto: Any) -> Address:
    """
    Gibt street/house_number/postal_code/town aus dem jeweiligen DTO zurück.
    Funktioniert für V1–V5, weil wir zur Laufzeit per hasattr/getattr gehen.
    """
    q = hospital_report_dto.Qualitaetsbericht

    # V1
    if hasattr(q, "Kontaktdaten") and q.Kontaktdaten:
        ha = getattr(q.Kontaktdaten, "Hausanschrift", None)
        if ha:
            return Address(
                street=getattr(ha, "Strasse", None),
                house_number=getattr(ha, "Hausnummer", None),
                postal_code=getattr(ha, "Postleitzahl", None),
                town=getattr(ha, "Ort", None),
            )

    # V2 (Hausanschrift in Kontaktdaten)
    kh = getattr(q, "Krankenhaus", None)
    if kh and getattr(kh, "Kontaktdaten", None):
        k = kh.Kontaktdaten
        ha = getattr(k, "Hausanschrift", None)
        if ha:
            return Address(
                street=getattr(ha, "Strasse", None),
                house_number=getattr(ha, "Hausnummer", None),
                postal_code=getattr(ha, "Postleitzahl", None),
                town=getattr(ha, "Ort", None),
            )

    # V3/V4: Kontakt_Zugang
    if kh and getattr(kh, "Kontaktdaten", None):
        z = getattr(kh.Kontaktdaten, "Kontakt_Zugang", None)
        if z:
            return Address(
                street=getattr(z, "Strasse", None),
                house_number=getattr(z, "Hausnummer", None),
                postal_code=getattr(z, "Postleitzahl", None),
                town=getattr(z, "Ort", None),
            )

    # V4/V5: Krankenhauskontaktdaten
    kk = None
    if kh and getattr(kh, "Krankenhauskontaktdaten", None):
        kk = kh.Krankenhauskontaktdaten
    elif kh and getattr(kh, "Mehrere_Standorte", None):
        kk = getattr(kh.Mehrere_Standorte, "Krankenhauskontaktdaten", None)
    elif kh and getattr(kh, "Ein_Standort", None):
        kk = getattr(kh.Ein_Standort, "Krankenhauskontaktdaten", None)

    if kk:
        z = getattr(kk, "Kontakt_Zugang", None)
        if z:
            return Address(
                street=getattr(z, "Strasse", None),
                house_number=getattr(z, "Hausnummer", None),
                postal_code=getattr(z, "Postleitzahl", None),
                town=getattr(z, "Ort", None),
            )

    return Address(None, None, None, None)


def format_address_for_geocoding(a: Address) -> str | None:
    parts = [
        f"{a.street or ''} {a.house_number or ''}".strip(),
        f"{a.postal_code or ''} {a.town or ''}".strip(),
        "Germany",
    ]
    s = ", ".join([p for p in parts if p.strip()])
    return s if s.strip() else None
