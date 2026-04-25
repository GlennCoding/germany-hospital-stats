# from ingestion.hospital_report.types.entities import (
#     HospitalReportEntity,
#     Department as DepartmentEntity,
#     Diagnosis as DiagnosisEntity,
#     Procedure as ProcedureEntity,
# )
# from ingestion.hospital_report.types.hopsital_report_dto import (
#     HospitalReportDTOV1,
#     HospitalReportDTOV2,
#     HospitalReportDTOV3,
#     HospitalReportDTOV4,
#     HospitalReportDTOV5,
#     OrganisationseinheitFachabteilung,
# )
# from shared.models.hospital_model import Hospital
# from shared.models.hospital_year_model import Hospital_Year
# from shared.models.department_model import Department
# from shared.models.department_year_model import Department_Year
# from shared.models.diagnosis_model import Diagnosis
# from shared.models.procedure_model import Procedure
# from shared.models.department_diagnosis_year_model import Department_Diagnosis_Year
# from shared.models.department_procedure_year_model import Department_Procedure_Year


# def _map_department(dept: OrganisationseinheitFachabteilung) -> DepartmentEntity:
#     # Fallzahlen
#     if dept.Fallzahlen_OE:
#         voll = int(dept.Fallzahlen_OE.Vollstationaere_Fallzahl or 0)
#         teil = int(dept.Fallzahlen_OE.Teilstationaere_Fallzahl or 0)
#         inpatient_cases = voll + teil
#     elif dept.Vollstationaere_Fallzahl is not None:
#         inpatient_cases = int(dept.Vollstationaere_Fallzahl)
#     elif dept.Stationaere_Fallzahl is not None:
#         inpatient_cases = int(dept.Stationaere_Fallzahl)
#     else:
#         inpatient_cases = 0

#     diagnoses = []
#     hd = dept.Hauptdiagnosen
#     if hasattr(hd, "Hauptdiagnose") and hd.Hauptdiagnose:
#         for d in hd.Hauptdiagnose:
#             diagnoses.append(
#                 DiagnosisEntity(
#                     icd_code=d.ICD_10,
#                     case_amount=int(d.Fallzahl) if d.Fallzahl is not None else None,
#                 )
#             )

#     procedures = []
#     pz = dept.Prozeduren
#     if hasattr(pz, "Verpflichtende_Angabe") and pz.Verpflichtende_Angabe:
#         for p in pz.Verpflichtende_Angabe.Prozedur:
#             procedures.append(
#                 ProcedureEntity(
#                     ops_code=p.OPS_301,
#                     case_amount=int(p.Anzahl) if p.Anzahl is not None else None,
#                 )
#             )

#     return DepartmentEntity(
#         classification_number=dept.Gliederungsnummer,
#         name=dept.Name,
#         inpatient_cases=inpatient_cases,
#         diagnoses=diagnoses,
#         procedures=procedures,
#     )


# def _extract_hospital_stats(q) -> dict:
#     fallzahlen = q.Fallzahlen

#     if fallzahlen and fallzahlen.Ambulante_Fallzahl:
#         outpatient_cases = int(fallzahlen.Ambulante_Fallzahl)
#     elif (
#         fallzahlen
#         and fallzahlen.Ambulante_Fallzahlen
#         and fallzahlen.Ambulante_Fallzahlen.Ambulante_Fallzahl
#     ):
#         outpatient_cases = int(fallzahlen.Ambulante_Fallzahlen.Ambulante_Fallzahl.Fallzahl or 0)
#     else:
#         outpatient_cases = 0

#     return dict(
#         bed_count=int(q.Anzahl_Betten) if q.Anzahl_Betten else 0,
#         inpatient_cases=int(fallzahlen.Vollstationaere_Fallzahl) if fallzahlen and fallzahlen.Vollstationaere_Fallzahl else 0,
#         partial_inpatient_cases=int(fallzahlen.Teilstationaere_Fallzahl) if fallzahlen and fallzahlen.Teilstationaere_Fallzahl else 0,
#         outpatient_cases=outpatient_cases,
#     )


# def map_hospital_report_dto_to_entity(
#     hospital_report: HospitalReportDTOV1 | HospitalReportDTOV2 | HospitalReportDTOV3 | HospitalReportDTOV4 | HospitalReportDTOV5,
#     year: int,
# ) -> HospitalReportEntity:

#     q = hospital_report.Qualitaetsbericht

#     # V1: 2008 / 2010
#     if isinstance(hospital_report, HospitalReportDTOV1):
#         k = q.Kontaktdaten
#         ik = q.Institutionskennzeichen.IK if q.Institutionskennzeichen else None
#         if isinstance(ik, list):
#             ik = ik[0]
#         name = q.Krankenhaus_Name
#         street = k.Hausanschrift.Strasse if k and k.Hausanschrift else None
#         house_number = k.Hausanschrift.Hausnummer if k and k.Hausanschrift else None
#         postal_code = k.Hausanschrift.Postleitzahl if k and k.Hausanschrift else None
#         town = k.Hausanschrift.Ort if k and k.Hausanschrift else None
#         phone_number = f"{k.Telefon.Vorwahl}/{k.Telefon.Rufnummer}" if k and k.Telefon else None
#         website_url = k.URL if k else None
#         email = k.Email if k else None

#     # V2: 2012 / 2013
#     elif isinstance(hospital_report, HospitalReportDTOV2):
#         k = q.Krankenhaus.Kontaktdaten
#         ik = k.IK if k else None
#         name = k.Name if k else None
#         street = k.Hausanschrift.Strasse if k and k.Hausanschrift else None
#         house_number = k.Hausanschrift.Hausnummer if k and k.Hausanschrift else None
#         postal_code = k.Hausanschrift.Postleitzahl if k and k.Hausanschrift else None
#         town = k.Hausanschrift.Ort if k and k.Hausanschrift else None
#         phone_number = f"{k.Telefon.Vorwahl}/{k.Telefon.Rufnummer}" if k and k.Telefon else None
#         website_url = k.URL if k else None
#         email = k.Email if k else None

#     # V3: 2014 – 2016
#     elif isinstance(hospital_report, HospitalReportDTOV3):
#         k = q.Krankenhaus.Kontaktdaten
#         z = k.Kontakt_Zugang if k else None
#         al = k.Aerztliche_Leitung.Kontakt_Person_lang if k and k.Aerztliche_Leitung else None
#         ik = k.IK if k else None
#         name = k.Name if k else None
#         street = z.Strasse if z else None
#         house_number = z.Hausnummer if z else None
#         postal_code = z.Postleitzahl if z else None
#         town = z.Ort if z else None
#         phone_number = f"{al.Telefon.Vorwahl}/{al.Telefon.Rufnummer}" if al and al.Telefon else None
#         website_url = z.URL_Zugang if z else None
#         email = al.Email if al else None

#     # V4: 2018
#     elif isinstance(hospital_report, HospitalReportDTOV4):
#         k = q.Krankenhaus.Krankenhauskontaktdaten
#         z = k.Kontakt_Zugang if k else None
#         al = k.Aerztliche_Leitung.Kontakt_Person_lang if k and k.Aerztliche_Leitung else None
#         ik = k.IK if k else None
#         name = k.Name if k else None
#         street = z.Strasse if z else None
#         house_number = z.Hausnummer if z else None
#         postal_code = z.Postleitzahl if z else None
#         town = z.Ort if z else None
#         phone_number = f"{al.Telefon.Vorwahl}/{al.Telefon.Rufnummer}" if al and al.Telefon else None
#         website_url = z.URL_Zugang if z else None
#         email = al.Email if al else None

#     # V5: 2020+
#     else:
#         krankenhaus = q.Krankenhaus
#         if krankenhaus.Mehrere_Standorte:
#             h = krankenhaus.Mehrere_Standorte.Krankenhauskontaktdaten
#         else:
#             h = krankenhaus.Ein_Standort.Krankenhauskontaktdaten
#         z = h.Kontakt_Zugang
#         ik = h.IK
#         name = h.Name
#         street = z.Strasse if z else None
#         house_number = z.Hausnummer if z else None
#         postal_code = z.Postleitzahl if z else None
#         town = z.Ort if z else None
#         phone_number = f"{h.Telefon.Vorwahl}/{h.Telefon.Rufnummer}" if h.Telefon else None
#         website_url = z.URL_Zugang if z else None
#         email = h.Email

#     stats = _extract_hospital_stats(q)
#     raw_depts = q.Organisationseinheiten_Fachabteilungen.Organisationseinheit_Fachabteilung
#     departments = [_map_department(dept) for dept in raw_depts]

#     return HospitalReportEntity(
#         name=name,
#         ik=ik,
#         year=year,
#         street=street,
#         house_number=house_number,
#         postal_code=postal_code,
#         town=town,
#         phone_number=phone_number,
#         website_url=website_url,
#         email=email,
#         departments=departments,
#         **stats,
#     )


# def map_hospital_report_entity_to_db_models(h: HospitalReportEntity):
#     hospital_model = Hospital(ik_number=h.ik)
#     hospital_year_model = Hospital_Year(
#         year=h.year,
#         name=h.name,
#         street=h.street,
#         house_number=h.house_number,
#         postal_code=h.postal_code,
#         town=h.town,
#         phone_number=h.phone_number,
#         website_url=h.website_url,
#         email=h.email,
#         bed_count=h.bed_count,
#         inpatient_cases=h.inpatient_cases,
#         partial_inpatient_cases=h.partial_inpatient_cases,
#         outpatient_cases=h.outpatient_cases,
#     )

#     dept_tuples = []
#     for dept in h.departments:
#         department_model = Department(
#             classification_number=dept.classification_number,
#         )
#         department_year_model = Department_Year(
#             year=h.year,
#             name=dept.name,
#             inpatient_cases=dept.inpatient_cases,
#         )
#         diagnosis_models = [Diagnosis(icd_code=d.icd_code) for d in dept.diagnoses]
#         procedure_models = [Procedure(ops_code=p.ops_code) for p in dept.procedures]

#         diagnosis_mappings = [
#             Department_Diagnosis_Year(case_amount=d.case_amount) for d in dept.diagnoses
#         ]
#         procedure_mappings = [
#             Department_Procedure_Year(case_amount=p.case_amount)
#             for p in dept.procedures
#         ]

#         dept_tuples.append((
#             department_model,
#             department_year_model,
#             list(zip(diagnosis_models, diagnosis_mappings)),
#             list(zip(procedure_models, procedure_mappings)),
#         ))

#     return hospital_model, hospital_year_model, dept_tuples
