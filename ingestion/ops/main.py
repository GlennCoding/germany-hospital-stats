import logging
from pathlib import Path
from pydantic import BaseModel, Field


class OPS_Term_Entity(BaseModel):
    ops_code: str
    term: str


logger = logging.getLogger(__name__)


class CorruptedLine(BaseModel):
    line_number: int
    reason: str
    raw_line: str


class OPSIngestionReport(BaseModel):
    file_path: str
    ingested_rows: int
    corrupted_lines: list[CorruptedLine] = Field(default_factory=list)

    @property
    def corrupted_line_count(self) -> int:
        return len(self.corrupted_lines)


class OPSParseResult(BaseModel):
    entries: list[OPS_Term_Entity]
    report: OPSIngestionReport


def parse_ops_file_with_report(
    filepath: str, *, log: logging.Logger | None = None
) -> OPSParseResult:
    results: list[OPS_Term_Entity] = []
    seen_rows: set[tuple[str, str]] = set()
    corrupted_lines: list[CorruptedLine] = []
    active_logger = log or logger
    file_name = Path(filepath).name

    def record_corrupted_line(
        line_number: int, reason: str, raw_line: str, *, level: int = logging.WARNING
    ) -> None:
        corrupted = CorruptedLine(
            line_number=line_number,
            reason=reason,
            raw_line=raw_line,
        )
        corrupted_lines.append(corrupted)
        active_logger.log(
            level,
            "Skipping corrupted OPS row",
            extra={
                "file_path": filepath,
                "file_name": file_name,
                "line_number": line_number,
                "reason": reason,
                "raw_line": raw_line,
            },
        )

    with open(filepath, "r", encoding="latin-1") as f:
        for line_number, line in enumerate(f, start=1):
            primary_codes = []
            text = None
            raw_line = line.rstrip("\n")

            line = line.strip()
            if not line:
                continue

            fields = line.split("|")
            if len(fields) != 5:
                record_corrupted_line(line_number, "invalid_field_count", raw_line)
                continue

            coding_type = fields[0].strip()
            # field indices:  0=type, 1=BfArM-nr, 2=primary1, 3=text
            primary_code_1 = fields[2].strip()
            primary_code_2 = fields[3].strip()
            text = fields[4].strip()

            # Type 0 = reference-only rows (no code) → skip
            if coding_type == "0":
                continue

            # Determine the OPS code(s) based on coding type
            match coding_type:
                case "1":
                    # Single code
                    primary_codes.append(primary_code_1)
                case "2":
                    # Two codes
                    primary_codes.append(primary_code_1)
                    primary_codes.append(primary_code_2)
                case _:
                    record_corrupted_line(
                        line_number, "unsupported_coding_type", raw_line
                    )
                    continue

            if not text:
                record_corrupted_line(line_number, "missing_text", raw_line)
                continue
            if len(primary_codes) == 0:
                record_corrupted_line(line_number, "missing_primary_code", raw_line)
                continue

            for ops_code in primary_codes:
                row_key = (ops_code, text)
                if row_key in seen_rows:
                    continue

                seen_rows.add(row_key)
                results.append(OPS_Term_Entity(ops_code=ops_code, term=text))

    report = OPSIngestionReport(
        file_path=filepath,
        ingested_rows=len(results),
        corrupted_lines=corrupted_lines,
    )
    active_logger.info(
        "Completed OPS ingestion",
        extra={
            "file_path": filepath,
            "file_name": file_name,
            "ingested_rows": report.ingested_rows,
            "corrupted_line_count": report.corrupted_line_count,
        },
    )
    return OPSParseResult(entries=results, report=report)


def parse_ops_file(filepath: str) -> list[OPS_Term_Entity]:
    return parse_ops_file_with_report(filepath).entries


if __name__ == "__main__":
    FILE_PATH = "./ingest/ops2026alpha_edvtxt_20251107.txt"

    parse_result = parse_ops_file_with_report(FILE_PATH)
    entries = parse_result.entries

    print(f"Parsed {len(entries)} OPS terms.\n")
    print(parse_result.report)
