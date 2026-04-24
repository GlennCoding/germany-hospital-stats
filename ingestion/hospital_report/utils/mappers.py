from ingestion.hospital_report.types.entities import (
    HospitalReportEntity,
    Department as DepartmentEntity,
)
from ingestion.hospital_report.types.entities import (
    Diagnosis as DiagnosisEntity,
    Procedure as ProcedureEntity,
)
from ingestion.hospital_report.types.hopsital_report_dto import (
    HospitalReportDTO,
    OrganisationseinheitFachabteilung,
)
from shared.models.hospital_model import Hospital
from shared.models.hospital_year_model import Hospital_Year
from shared.models.department_model import Department
from shared.models.department_year_model import Department_Year
from shared.models.diagnosis_model import Diagnosis
from shared.models.procedure_model import Procedure
from shared.models.department_diagnosis_year_model import Department_Diagnosis_Year
from shared.models.department_procedure_year_model import Department_Procedure_Year


def _map_department(dept: OrganisationseinheitFachabteilung) -> DepartmentEntity:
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
        diagnoses=diagnoses,
        procedures=procedures,
    )


def map_hospital_report_dto_to_entity(
    hospital_report: HospitalReportDTO, year: int
) -> HospitalReportEntity:
    h = (
        hospital_report.Qualitaetsbericht.Krankenhaus.Mehrere_Standorte.Krankenhauskontaktdaten
    )
    phone = None
    if h.Telefon:
        phone = f"{h.Telefon.Vorwahl}{h.Telefon.Rufnummer}"

    raw_depts = (
        hospital_report.Qualitaetsbericht.Organisationseinheiten_Fachabteilungen.Organisationseinheit_Fachabteilung
    )
    departments = [_map_department(dept) for dept in raw_depts]

    return HospitalReportEntity(
        name=h.Name,
        ik=h.IK,
        year=year,
        street=h.Kontakt_Zugang.Strasse,
        house_number=h.Kontakt_Zugang.Hausnummer,
        postal_code=h.Kontakt_Zugang.Postleitzahl,
        town=h.Kontakt_Zugang.Ort,
        phone_number=phone,
        website_url=h.Kontakt_Zugang.URL_Zugang,
        email=h.Email,
        departments=departments,
    )


def map_hospital_report_entity_to_db_models(h: HospitalReportEntity):
    hospital_model = Hospital(ik_number=h.ik)
    hospital_year_model = Hospital_Year(
        year=h.year,
        name=h.name,
        street=h.street,
        house_number=h.house_number,
        postal_code=h.postal_code,
        town=h.town,
        phone_number=h.phone_number,
        website_url=h.website_url,
        email=h.email,
    )

    dept_tuples = []
    for dept in h.departments:
        department_model = Department(
            classification_number=dept.classification_number,
        )
        department_year_model = Department_Year(
            year=h.year,
            name=dept.name,
        )
        # Stammdaten
        diagnosis_models = [Diagnosis(icd_code=d.icd_code) for d in dept.diagnoses]
        procedure_models = [Procedure(ops_code=p.ops_code) for p in dept.procedures]

        # Mapping mit case_amount
        diagnosis_mappings = [
            Department_Diagnosis_Year(case_amount=d.case_amount) for d in dept.diagnoses
        ]
        procedure_mappings = [
            Department_Procedure_Year(case_amount=p.case_amount)
            for p in dept.procedures
        ]

        dept_tuples.append(
            (
                department_model,
                department_year_model,
                list(zip(diagnosis_models, diagnosis_mappings)),
                list(zip(procedure_models, procedure_mappings)),
            )
        )

    return hospital_model, hospital_year_model, dept_tuples
