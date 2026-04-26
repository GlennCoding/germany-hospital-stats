from shared.models import *
from ingestion.hospital_report.types.entities import HospitalReportEntity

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
        bed_count=h.bed_count,
        inpatient_cases=h.inpatient_cases,
        partial_inpatient_cases=h.partial_inpatient_cases,
        outpatient_cases=h.outpatient_cases,
        latitude = h.latitude,
        longitude = h.longitude,
        state = h.state
    )

    dept_tuples = []
    for dept in h.departments:
        department_model = Department(
            classification_number=dept.classification_number,
        )
        department_year_model = Department_Year(
            year=h.year,
            name=dept.name,
            inpatient_cases=dept.inpatient_cases,
        )
        diagnosis_models = [Diagnosis(icd_code=d.icd_code) for d in dept.diagnoses]
        procedure_models = [Procedure(ops_code=p.ops_code) for p in dept.procedures]

        diagnosis_mappings = [
            Department_Diagnosis_Year(case_amount=d.case_amount) for d in dept.diagnoses
        ]
        procedure_mappings = [
            Department_Procedure_Year(case_amount=p.case_amount)
            for p in dept.procedures
        ]

        dept_tuples.append((
            department_model,
            department_year_model,
            list(zip(diagnosis_models, diagnosis_mappings)),
            list(zip(procedure_models, procedure_mappings)),
        ))

    return hospital_model, hospital_year_model, dept_tuples
