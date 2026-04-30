from ingestion.hospital_report.types.dto import *
from ingestion.hospital_report.types.entities import (
    HospitalReportEntity,
    Department as DepartmentEntity,
    Diagnosis as DiagnosisEntity,
    Procedure as ProcedureEntity,
)

def _map_department(dept: OrganisationseinheitFachabteilung) -> DepartmentEntity:
    # Fallzahlen
    if dept.Fallzahlen_OE:
        voll = int(dept.Fallzahlen_OE.Vollstationaere_Fallzahl or 0)
        teil = int(dept.Fallzahlen_OE.Teilstationaere_Fallzahl or 0)
        inpatient_cases = voll + teil
    elif dept.Vollstationaere_Fallzahl is not None:
        inpatient_cases = int(dept.Vollstationaere_Fallzahl)
    elif dept.Stationaere_Fallzahl is not None:
        inpatient_cases = int(dept.Stationaere_Fallzahl)
    else:
        inpatient_cases = 0

    diagnoses = []
    hd = dept.Hauptdiagnosen
    if hasattr(hd, "Hauptdiagnose") and hd.Hauptdiagnose:
        for d in hd.Hauptdiagnose:
            diagnoses.append(
                DiagnosisEntity(
                    icd_code=d.ICD_10,
                    case_amount=int(d.Fallzahl) if d.Fallzahl is not None else None,
                )
            )

    procedures = []
    pz = dept.Prozeduren
    if hasattr(pz, "Verpflichtende_Angabe") and pz.Verpflichtende_Angabe:
        for p in pz.Verpflichtende_Angabe.Prozedur:
            procedures.append(
                ProcedureEntity(
                    ops_code=p.OPS_301,
                    case_amount=int(p.Anzahl) if p.Anzahl is not None else None,
                )
            )

    return DepartmentEntity(
        classification_number=dept.Gliederungsnummer,
        name=dept.Name,
        inpatient_cases=inpatient_cases,
        diagnoses=diagnoses,
        procedures=procedures,
    )


def _extract_hospital_stats(q) -> dict:
    fallzahlen = q.Fallzahlen

    if fallzahlen and fallzahlen.Ambulante_Fallzahl:
        outpatient_cases = int(fallzahlen.Ambulante_Fallzahl)
    elif (
        fallzahlen
        and fallzahlen.Ambulante_Fallzahlen
        and fallzahlen.Ambulante_Fallzahlen.Ambulante_Fallzahl
    ):
        outpatient_cases = sum(
            int(item.Fallzahl or 0)
            for item in fallzahlen.Ambulante_Fallzahlen.Ambulante_Fallzahl
        )
    else:
        outpatient_cases = 0

    return dict(
        bed_count=int(q.Anzahl_Betten) if q.Anzahl_Betten else 0,
        inpatient_cases=int(fallzahlen.Vollstationaere_Fallzahl) if fallzahlen and fallzahlen.Vollstationaere_Fallzahl else 0,
        partial_inpatient_cases=int(fallzahlen.Teilstationaere_Fallzahl) if fallzahlen and fallzahlen.Teilstationaere_Fallzahl else 0,
        outpatient_cases=outpatient_cases,
    )


def map_hospital_report_dto_to_entity(
    hospital_report: HospitalReportDTOV1 | HospitalReportDTOV2 | HospitalReportDTOV3 | HospitalReportDTOV4 | HospitalReportDTOV5,
    year: int,
    latitude: float,
    longitude: float,
    bundesland: str
) -> HospitalReportEntity:

    q = hospital_report.Qualitaetsbericht

    # V1: 2008 / 2010
    if isinstance(hospital_report, HospitalReportDTOV1):
        k = q.Kontaktdaten
        ik = q.Institutionskennzeichen.IK if q.Institutionskennzeichen else None
        if isinstance(ik, list):
            ik = ik[0]
        name = q.Krankenhaus_Name
        street = k.Hausanschrift.Strasse if k and k.Hausanschrift else None
        house_number = k.Hausanschrift.Hausnummer if k and k.Hausanschrift else None
        postal_code = k.Hausanschrift.Postleitzahl if k and k.Hausanschrift else None
        town = k.Hausanschrift.Ort if k and k.Hausanschrift else None
        phone_number = f"{k.Telefon.Vorwahl}/{k.Telefon.Rufnummer}" if k and k.Telefon else None
        website_url = k.URL if k else None
        email = k.Email if k else None

    # V2: 2012 / 2013
    elif isinstance(hospital_report, HospitalReportDTOV2):
        k = q.Krankenhaus.Kontaktdaten
        ik = k.IK if k else None
        name = k.Name if k else None
        street = k.Hausanschrift.Strasse if k and k.Hausanschrift else None
        house_number = k.Hausanschrift.Hausnummer if k and k.Hausanschrift else None
        postal_code = k.Hausanschrift.Postleitzahl if k and k.Hausanschrift else None
        town = k.Hausanschrift.Ort if k and k.Hausanschrift else None
        phone_number = f"{k.Telefon.Vorwahl}/{k.Telefon.Rufnummer}" if k and k.Telefon else None
        website_url = k.URL if k else None
        email = k.Email if k else None

    # V3: 2014 – 2016
    elif isinstance(hospital_report, HospitalReportDTOV3):
        k = q.Krankenhaus.Kontaktdaten
        z = k.Kontakt_Zugang if k else None
        al = k.Aerztliche_Leitung.Kontakt_Person_lang if k and k.Aerztliche_Leitung else None
        ik = k.IK if k else None
        name = k.Name if k else None
        street = z.Strasse if z else None
        house_number = z.Hausnummer if z else None
        postal_code = z.Postleitzahl if z else None
        town = z.Ort if z else None
        phone_number = f"{al.Telefon.Vorwahl}/{al.Telefon.Rufnummer}" if al and al.Telefon else None
        website_url = z.URL_Zugang if z else None
        email = al.Email if al else None

    # V4: 2018
    elif isinstance(hospital_report, HospitalReportDTOV4):
        k = q.Krankenhaus.Krankenhauskontaktdaten
        z = k.Kontakt_Zugang if k else None
        al = k.Aerztliche_Leitung.Kontakt_Person_lang if k and k.Aerztliche_Leitung else None
        ik = k.IK if k else None
        name = k.Name if k else None
        street = z.Strasse if z else None
        house_number = z.Hausnummer if z else None
        postal_code = z.Postleitzahl if z else None
        town = z.Ort if z else None
        phone_number = f"{al.Telefon.Vorwahl}/{al.Telefon.Rufnummer}" if al and al.Telefon else None
        website_url = z.URL_Zugang if z else None
        email = al.Email if al else None

    # V5: 2020+
    else:
        krankenhaus = q.Krankenhaus
        if krankenhaus.Mehrere_Standorte:
            h = krankenhaus.Mehrere_Standorte.Krankenhauskontaktdaten
        else:
            h = krankenhaus.Ein_Standort.Krankenhauskontaktdaten
        z = h.Kontakt_Zugang
        ik = h.IK
        name = h.Name
        street = z.Strasse if z else None
        house_number = z.Hausnummer if z else None
        postal_code = z.Postleitzahl if z else None
        town = z.Ort if z else None
        phone_number = f"{h.Telefon.Vorwahl}/{h.Telefon.Rufnummer}" if h.Telefon else None
        website_url = z.URL_Zugang if z else None
        email = h.Email

    stats = _extract_hospital_stats(q)
    raw_depts = q.Organisationseinheiten_Fachabteilungen.Organisationseinheit_Fachabteilung
    departments = [_map_department(dept) for dept in raw_depts]

    return HospitalReportEntity(
        name=name,
        ik=ik,
        year=year,
        street=street,
        house_number=house_number,
        postal_code=postal_code,
        town=town,
        phone_number=phone_number,
        website_url=website_url,
        email=email,
        departments=departments,
        latitude=latitude,
        longitude=longitude,
        state=bundesland,
        **stats,
    )

