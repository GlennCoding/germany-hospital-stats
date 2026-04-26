import logging
from pathlib import Path
from pydantic import BaseModel, Field

from ingestion.icd.types import ICD_Term_Entity
from ingestion.icd.repository import (
    DiagnosisTermIngestionSummary,
    ingest_diagnosis_terms,
)
from shared.database import get_sync_db
from sqlalchemy.orm import Session


logger = logging.getLogger(__name__)


class CorruptedLine(BaseModel):
    line_number: int
    reason: str
    raw_line: str


class ICDIngestionReport(BaseModel):
    file_path: str
    ingested_rows: int
    corrupted_lines: list[CorruptedLine] = Field(default_factory=list)

    @property
    def corrupted_line_count(self) -> int:
        return len(self.corrupted_lines)


class ICDParseResult(BaseModel):
    entries: list[ICD_Term_Entity]
    report: ICDIngestionReport


class ICDDirectoryParseResult(BaseModel):
    file_results: list[ICDParseResult]

    @property
    def entries(self) -> list[ICD_Term_Entity]:
        results: list[ICD_Term_Entity] = []
        for file_result in self.file_results:
            results.extend(file_result.entries)
        return results


class ICDDirectoryIngestionResult(BaseModel):
    parse_result: ICDDirectoryParseResult
    ingestion_summary: DiagnosisTermIngestionSummary


def get_icd_txt_files(directory_path: str) -> list[Path]:
    directory = Path(directory_path)
    if not directory.is_dir():
        raise ValueError(f"ICD path is not a directory: {directory_path}")

    files = sorted(path for path in directory.iterdir() if path.is_file())
    invalid_files = [path.name for path in files if path.suffix.lower() != ".txt"]
    if invalid_files:
        raise ValueError(
            "ICD directory contains non-.txt files: " + ", ".join(invalid_files)
        )

    txt_files = [path for path in files if path.suffix.lower() == ".txt"]
    if not txt_files:
        raise ValueError(f"ICD directory does not contain any .txt files: {directory_path}")

    return txt_files


def parse_icd_file_with_report(
    filepath: str, *, log: logging.Logger | None = None
) -> ICDParseResult:
    """Parse the ICD-10-GM alphabetical index pipe-delimited file."""
    results: list[ICD_Term_Entity] = []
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
            "Skipping corrupted ICD row",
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
            if len(fields) != 8:
                record_corrupted_line(line_number, "invalid_field_count", raw_line)
                continue

            coding_type = fields[0].strip()
            # field indices:  0=type, 1=nr, 2=print, 3=primary1, 4=star, 5=additional, 6=primary2, 7=text
            primary_code_1 = fields[3].strip()
            primary_code_2 = fields[6].strip()
            text = fields[7].strip()

            # Type 0 = reference-only rows (no code) → skip
            if coding_type == "0":
                continue

            # Determine the ICD code(s) based on coding type
            match coding_type:
                case "1":
                    # Single primary code
                    primary_codes.append(primary_code_1)
                case "2":
                    # Cross + star code → combine
                    primary_codes.append(primary_code_1)
                case "3":
                    # Primary + additional (!) code
                    primary_codes.append(primary_code_1)
                case "4":
                    # Cross + star + additional
                    primary_codes.append(primary_code_1)
                case "5":
                    # Additional code only
                    continue
                case "6":
                    # Two primary codes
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

            for icd_code in primary_codes:
                row_key = (icd_code, text)
                if row_key in seen_rows:
                    continue

                seen_rows.add(row_key)
                results.append(ICD_Term_Entity(icd_code=icd_code, term=text))

    report = ICDIngestionReport(
        file_path=filepath,
        ingested_rows=len(results),
        corrupted_lines=corrupted_lines,
    )
    active_logger.info(
        "Completed ICD ingestion",
        extra={
            "file_path": filepath,
            "file_name": file_name,
            "ingested_rows": report.ingested_rows,
            "corrupted_line_count": report.corrupted_line_count,
        },
    )
    return ICDParseResult(entries=results, report=report)


def parse_icd_file(filepath: str) -> list[ICD_Term_Entity]:
    return parse_icd_file_with_report(filepath).entries


def parse_icd_directory_with_report(directory_path: str) -> ICDDirectoryParseResult:
    file_results = [
        parse_icd_file_with_report(str(file_path))
        for file_path in get_icd_txt_files(directory_path)
    ]
    return ICDDirectoryParseResult(file_results=file_results)


def ingest_icd_terms(
    session: Session, diagnosis_term_entities: list[ICD_Term_Entity]
) -> DiagnosisTermIngestionSummary:
    return ingest_diagnosis_terms(session, diagnosis_term_entities)


def ingest_icd_terms_from_file(
    session: Session, filepath: str
) -> tuple[ICDParseResult, DiagnosisTermIngestionSummary]:
    parse_result = parse_icd_file_with_report(filepath)
    ingest_result = ingest_icd_terms(session, parse_result.entries)
    return parse_result, ingest_result


def ingest_icd_terms_from_directory(
    session: Session, directory_path: str
) -> ICDDirectoryIngestionResult:
    parse_result = parse_icd_directory_with_report(directory_path)
    ingestion_summary = ingest_icd_terms(session, parse_result.entries)
    return ICDDirectoryIngestionResult(
        parse_result=parse_result,
        ingestion_summary=ingestion_summary,
    )


if __name__ == "__main__":
    DIRECTORY_PATH = "./data-sets/icd"
    session = get_sync_db()
    try:
        ingestion_result = ingest_icd_terms_from_directory(session, DIRECTORY_PATH)
        print(f"Parsed {len(ingestion_result.parse_result.entries)} ICD terms.\n")
        print(ingestion_result.ingestion_summary)
    finally:
        session.close()
