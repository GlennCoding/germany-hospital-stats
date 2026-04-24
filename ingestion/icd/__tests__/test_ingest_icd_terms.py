from __future__ import annotations

from pathlib import Path

import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker

from ingestion.icd.main import (
    get_icd_txt_files,
    ingest_icd_terms_from_directory,
    ingest_icd_terms_from_file,
)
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


def test_ingest_icd_terms_from_directory_writes_terms_from_all_txt_files(
    tmp_path: Path,
) -> None:
    (tmp_path / "a.txt").write_text("1|1|0|A00||||Cholera\n", encoding="latin-1")
    (tmp_path / "b.txt").write_text("1|1|0|A01||||Typhoid fever\n", encoding="latin-1")

    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    session = SessionLocal()

    try:
        result = ingest_icd_terms_from_directory(session, str(tmp_path))

        assert len(result.parse_result.file_results) == 2
        assert [(entry.icd_code, entry.term) for entry in result.parse_result.entries] == [
            ("A00", "Cholera"),
            ("A01", "Typhoid fever"),
        ]
        assert result.ingestion_summary.inserted == 2
        assert result.ingestion_summary.created_diagnoses == 2
        assert result.ingestion_summary.skipped_duplicates == 0
        assert len(session.scalars(select(DiagnosisTerm)).all()) == 2
    finally:
        session.close()
        engine.dispose()


def test_get_icd_txt_files_raises_for_non_txt_files(tmp_path: Path) -> None:
    (tmp_path / "valid.txt").write_text("1|1|0|A00||||Cholera\n", encoding="latin-1")
    (tmp_path / "invalid.json").write_text("{}", encoding="utf-8")

    with pytest.raises(ValueError, match="non-.txt files"):
        get_icd_txt_files(str(tmp_path))
