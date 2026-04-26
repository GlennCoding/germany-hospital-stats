from __future__ import annotations
from itertools import islice
import logging

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from ingestion.icd.entities import ICD_Term_Entity
from shared.models.diagnosis_model import Diagnosis
from shared.models.diagnosis_term_model import DiagnosisTerm

BATCH_SIZE = 500

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger(__name__)


def batched(iterable, n):
    it = iter(iterable)
    while chunk := list(islice(it, n)):
        yield chunk


def ingest_batch(batch: list[ICD_Term_Entity], session: Session) -> tuple[int, int]:
    icd_codes = {e.icd_code for e in batch}

    # Save existing icd_codes
    existing = {
        d.icd_code: d.id
        for d in session.execute(
            select(Diagnosis).where(Diagnosis.icd_code.in_(icd_codes))
        ).scalars()
    }

    missing = icd_codes - existing.keys()
    if missing:
        new_diagnoses = [Diagnosis(icd_code=code) for code in missing]
        session.add_all(new_diagnoses)
        session.flush()
        for p in new_diagnoses:
            existing[p.icd_code] = p.id

    term_rows = [{"icd_id": existing[e.icd_code], "term": e.term} for e in batch]
    result = session.execute(
        insert(DiagnosisTerm)
        .values(term_rows)
        .on_conflict_do_nothing(index_elements=["icd_id", "term"])
        .returning(DiagnosisTerm.id)
    )

    return len(missing), len(result.fetchall())


def ingest_entities_into_db(entities: list[ICD_Term_Entity], session: Session) -> None:
    total = len(entities)
    log.info(f"Ingesting {total} entities in batches of {BATCH_SIZE}")

    for i, batch in enumerate(batched(entities, BATCH_SIZE), start=1):
        procs, terms = ingest_batch(batch, session)
        session.commit()
        log.info(
            f"Batch {i}: +{procs} diagnoses, +{terms} terms "
            f"({min(i * BATCH_SIZE, total)}/{total} processed)"
        )

    log.info("Done.")
