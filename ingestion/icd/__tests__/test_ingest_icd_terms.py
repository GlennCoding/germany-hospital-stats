from __future__ import annotations

from pathlib import Path

from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker

from ingestion.icd.main import ingest_icd_terms_from_file
from shared.database import Base
from shared.models.diagnosis_term_model import DiagnosisTerm


def test_ingest_icd_terms_from_file_writes_terms(tmp_path: Path) -> None:
    path = tmp_path / "icd.txt"
    path.write_text("1|1|0|A00||||Cholera\n", encoding="latin-1")

    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    session = SessionLocal()

    try:
        parse_result, ingest_result = ingest_icd_terms_from_file(session, str(path))

        assert [(entry.icd_code, entry.term) for entry in parse_result.entries] == [
            ("A00", "Cholera")
        ]
        assert ingest_result.inserted == 1
        assert ingest_result.created_diagnoses == 1
        assert ingest_result.skipped_duplicates == 0
        assert session.scalars(select(DiagnosisTerm)).all()[0].term == "Cholera"
    finally:
        session.close()
        engine.dispose()
