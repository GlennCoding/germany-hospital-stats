from __future__ import annotations

import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker

from ingestion.icd.repository import ingest_diagnosis_terms
from ingestion.icd.types import ICD_Term_Entity
from shared.database import Base
from shared.models.diagnosis_model import Diagnosis
from shared.models.diagnosis_term_model import DiagnosisTerm


@pytest.fixture()
def session():
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
        engine.dispose()


def test_inserts_term_for_existing_diagnosis(session) -> None:
    diagnosis = Diagnosis(icd_code="A00")
    session.add(diagnosis)
    session.flush()

    result = ingest_diagnosis_terms(
        session,
        [ICD_Term_Entity(icd_code="A00", term="Cholera")],
    )

    terms = session.scalars(select(DiagnosisTerm)).all()

    assert result.inserted == 1
    assert result.created_diagnoses == 0
    assert result.skipped_duplicates == 0
    assert len(terms) == 1
    assert terms[0].icd_id == diagnosis.id
    assert terms[0].term == "Cholera"


def test_skips_duplicate_term_rows(session) -> None:
    diagnosis = Diagnosis(icd_code="A00")
    session.add(diagnosis)
    session.flush()
    session.add(DiagnosisTerm(icd_id=diagnosis.id, term="Cholera"))
    session.flush()

    result = ingest_diagnosis_terms(
        session,
        [
            ICD_Term_Entity(icd_code="A00", term="Cholera"),
            ICD_Term_Entity(icd_code="A00", term="Cholera"),
        ],
    )

    terms = session.scalars(select(DiagnosisTerm)).all()

    assert result.inserted == 0
    assert result.created_diagnoses == 0
    assert result.skipped_duplicates == 2
    assert len(terms) == 1


def test_creates_missing_diagnosis_and_inserts_term(session) -> None:
    result = ingest_diagnosis_terms(
        session,
        [ICD_Term_Entity(icd_code="A00", term="Cholera")],
    )

    diagnoses = session.scalars(select(Diagnosis)).all()
    terms = session.scalars(select(DiagnosisTerm)).all()

    assert result.inserted == 1
    assert result.created_diagnoses == 1
    assert result.skipped_duplicates == 0
    assert len(diagnoses) == 1
    assert diagnoses[0].icd_code == "A00"
    assert len(terms) == 1
    assert terms[0].icd_id == diagnoses[0].id
    assert terms[0].term == "Cholera"


def test_reuses_created_diagnosis_for_multiple_terms_of_same_code(session) -> None:
    result = ingest_diagnosis_terms(
        session,
        [
            ICD_Term_Entity(icd_code="A00", term="Cholera"),
            ICD_Term_Entity(icd_code="A00", term="Asiatic cholera"),
        ],
    )

    diagnoses = session.scalars(select(Diagnosis)).all()
    terms = session.scalars(select(DiagnosisTerm)).all()

    assert result.inserted == 2
    assert result.created_diagnoses == 1
    assert result.skipped_duplicates == 0
    assert len(diagnoses) == 1
    assert diagnoses[0].icd_code == "A00"
    assert len(terms) == 2
    assert {term.term for term in terms} == {"Cholera", "Asiatic cholera"}


def test_creates_diagnosis_for_unknown_code(session) -> None:
    session.add(Diagnosis(icd_code="A00"))
    session.flush()

    result = ingest_diagnosis_terms(
        session,
        [ICD_Term_Entity(icd_code="A99", term="Unknown")],
    )

    diagnoses = session.scalars(select(Diagnosis)).all()
    terms = session.scalars(select(DiagnosisTerm)).all()

    assert result.inserted == 1
    assert result.created_diagnoses == 1
    assert result.skipped_duplicates == 0
    assert {diagnosis.icd_code for diagnosis in diagnoses} == {"A00", "A99"}
    assert len(terms) == 1
    assert terms[0].term == "Unknown"
