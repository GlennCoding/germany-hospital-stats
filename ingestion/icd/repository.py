from __future__ import annotations

from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from ingestion.icd.types import ICD_Term_Entity
from shared.models.diagnosis_model import Diagnosis
from shared.models.diagnosis_term_model import DiagnosisTerm


class DiagnosisTermIngestionSummary(BaseModel):
    inserted: int
    created_diagnoses: int
    skipped_duplicates: int


def get_diagnosis_by_icd_code(session: Session, icd_code: str) -> Diagnosis | None:
    return session.scalar(select(Diagnosis).where(Diagnosis.icd_code == icd_code))


def get_or_create_diagnosis(session: Session, icd_code: str) -> tuple[Diagnosis, bool]:
    diagnosis = get_diagnosis_by_icd_code(session, icd_code)
    if diagnosis is not None:
        return diagnosis, False

    diagnosis = Diagnosis(icd_code=icd_code)
    session.add(diagnosis)
    session.flush()
    return diagnosis, True


def get_existing_diagnosis_term(
    session: Session, *, diagnosis_id: int, term: str
) -> DiagnosisTerm | None:
    stmt = select(DiagnosisTerm).where(
        DiagnosisTerm.icd_id == diagnosis_id,
        DiagnosisTerm.term == term,
    )
    return session.scalar(stmt)


def ingest_diagnosis_term(
    session: Session, diagnosis_term_entity: ICD_Term_Entity
) -> DiagnosisTerm:
    diagnosis, _ = get_or_create_diagnosis(session, diagnosis_term_entity.icd_code)

    existing_term = get_existing_diagnosis_term(
        session,
        diagnosis_id=diagnosis.id,
        term=diagnosis_term_entity.term,
    )
    if existing_term is not None:
        return existing_term

    diagnosis_term = DiagnosisTerm(icd_id=diagnosis.id, term=diagnosis_term_entity.term)
    session.add(diagnosis_term)
    session.flush()
    return diagnosis_term


def ingest_diagnosis_terms(
    session: Session, diagnosis_term_entities: list[ICD_Term_Entity]
) -> DiagnosisTermIngestionSummary:
    inserted = 0
    created_diagnoses = 0
    skipped_duplicates = 0

    for entity in diagnosis_term_entities:
        diagnosis, was_created = get_or_create_diagnosis(session, entity.icd_code)
        if was_created:
            created_diagnoses += 1

        existing_term = get_existing_diagnosis_term(
            session,
            diagnosis_id=diagnosis.id,
            term=entity.term,
        )
        if existing_term is not None:
            skipped_duplicates += 1
            continue

        session.add(DiagnosisTerm(icd_id=diagnosis.id, term=entity.term))
        inserted += 1

    session.flush()
    return DiagnosisTermIngestionSummary(
        inserted=inserted,
        created_diagnoses=created_diagnoses,
        skipped_duplicates=skipped_duplicates,
    )
