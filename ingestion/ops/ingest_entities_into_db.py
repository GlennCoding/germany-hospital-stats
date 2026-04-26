import logging
from itertools import islice

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session
from shared.models.procedure_model import Procedure
from shared.models.procedure_term_model import ProcedureTerm

from ingestion.ops.entities import OPS_Term_Entity


BATCH_SIZE = 500

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger(__name__)


def batched(iterable, n):
    it = iter(iterable)
    while chunk := list(islice(it, n)):
        yield chunk


def ingest_batch(batch: list[OPS_Term_Entity], session: Session) -> tuple[int, int]:
    ops_codes = {e.ops_code for e in batch}

    # Save existing ops_codes
    existing = {
        p.ops_code: p.id
        for p in session.execute(
            select(Procedure).where(Procedure.ops_code.in_(ops_codes))
        ).scalars()
    }

    missing = ops_codes - existing.keys()
    if missing:
        new_procedures = [Procedure(ops_code=code) for code in missing]
        session.add_all(new_procedures)
        session.flush()
        for p in new_procedures:
            existing[p.ops_code] = p.id

    term_rows = [{"procedure_id": existing[e.ops_code], "term": e.term} for e in batch]
    result = session.execute(
        insert(ProcedureTerm)
        .values(term_rows)
        .on_conflict_do_nothing(index_elements=["procedure_id", "term"])
        .returning(ProcedureTerm.id)
    )

    return len(missing), len(result.fetchall())


def ingest_entities_into_db(entities: list[OPS_Term_Entity], session: Session) -> None:
    total = len(entities)
    log.info(f"Ingesting {total} entities in batches of {BATCH_SIZE}")

    for i, batch in enumerate(batched(entities, BATCH_SIZE), start=1):
        procs, terms = ingest_batch(batch, session)
        session.commit()
        log.info(
            f"Batch {i}: +{procs} procedures, +{terms} terms "
            f"({min(i * BATCH_SIZE, total)}/{total} processed)"
        )

    log.info("Done.")
