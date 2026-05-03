import logging
from pydantic import BaseModel
from .ingest_entities_into_db import ingest_entities_into_db
from .entities import OPS_Term_Entity
from shared.database import get_sync_db


class ParsingError(Exception):
    def __init__(self, line_number: int, reason: str, raw_line: str):
        self.line_number = line_number
        self.reason = reason
        self.raw_line = raw_line
        super().__init__(f"line {line_number}: {reason}: {raw_line}")


class CorruptedLine(BaseModel):
    line_number: int
    reason: str
    raw_line: str


def replace_umlauts(text: str) -> str:
    return (
        text.replace("ä", "ae")
        .replace("ö", "oe")
        .replace("ü", "ue")
        .replace("Ä", "Ae")
        .replace("Ö", "Oe")
        .replace("Ü", "Ue")
        .replace("ß", "ss")
    )


def map_ops_line_to_entities(
    fields: list[str], line_number: int, raw_line: str
) -> list[OPS_Term_Entity] | None:
    # field indices:  0=type, 1=BfArM-nr, 2=primary1, 3=primary2, 4=text
    coding_type = fields[0].strip()
    primary_code_1 = fields[2].strip()
    primary_code_2 = fields[3].strip()
    text = replace_umlauts(fields[4].strip())

    if coding_type == "0":
        return []
    if not text:
        raise ParsingError(line_number, "missing_text", raw_line)

    primary_codes = []

    # Determine the OPS code(s) based on coding type
    match coding_type:
        case "1":
            # Single code
            if primary_code_1 != "":
                primary_codes.append(primary_code_1)
        case "2":
            # Two codes
            if primary_code_1 != "":
                primary_codes.append(primary_code_1)
            if primary_code_2 != "":
                primary_codes.append(primary_code_2)
        case _:
            raise ParsingError(line_number, "unsupported_coding_type", raw_line)

    if len(primary_codes) == 0:
        raise ParsingError(line_number, "missing_primary_code", raw_line)

    entities = []

    for ops_code in primary_codes:
        entities.append(OPS_Term_Entity(ops_code=ops_code, term=text))

    return entities


def get_fields(line, line_number, raw_line):
    stripped_line = line.strip()

    fields = stripped_line.split("|")
    if len(fields) != 5:
        raise ParsingError(line_number, "invalid_field_count", raw_line)

    return fields


def parse_ops_file(
    filepath: str, *, log: logging.Logger | None = None
) -> list[OPS_Term_Entity]:
    results: list[OPS_Term_Entity] = []
    seen_entities: set[OPS_Term_Entity] = set()
    active_logger = log or logging.getLogger(__name__)

    with open(filepath, "r", encoding="utf-8") as f:
        for line_number, line in enumerate(f, start=1):
            raw_line = line.rstrip("\n")

            try:
                fields = get_fields(line, line_number, raw_line)
            except ParsingError as e:
                active_logger.warning(str(e))
                continue

            try:
                entities = map_ops_line_to_entities(
                    fields,
                    line_number,
                    raw_line,
                )

                for entity in entities:
                    if entity in seen_entities:
                        continue
                    seen_entities.add(entity)
                    results.append(entity)
            except ParsingError as e:
                active_logger.warning(str(e))

    return results


if __name__ == "__main__":
    FILE_PATH = "data_sets/ops/ops2026alpha_edvtxt_20251107.txt"

    session = get_sync_db()

    ops_term_entities = parse_ops_file(FILE_PATH)
    print(f"Parsed {len(ops_term_entities)} OPS terms.\n")

    try:
        ingest_entities_into_db(ops_term_entities, session)
    finally:
        session.close()
