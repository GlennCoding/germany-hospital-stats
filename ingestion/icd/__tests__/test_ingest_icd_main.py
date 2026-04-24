from __future__ import annotations

import logging
from pathlib import Path

import pytest

from ingestion.icd.main import parse_icd_file, parse_icd_file_with_report


def test_parses_success_cases(tmp_path: Path) -> None:
    path = tmp_path / "icd.txt"
    path.write_text(
        "\n".join(
            [
                "1|1|0|A00||||Cholera",
                "2|2|0|A01+|B77*|||Typhus mit Sterncode",
                "3|3|0|A02||B99||Primary plus additional",
                "4|4|0|A03+|A03*|B88||Cross star additional",
                "5|5|0|||C77||Additional only, to be skipped",
                "6|6|0|A04|||A05|Two primary codes",
            ]
        )
        + "\n",
        encoding="latin-1",
    )

    entries = parse_icd_file(str(path))

    assert [(entry.icd_code, entry.term) for entry in entries] == [
        ("A00", "Cholera"),
        ("A01+", "Typhus mit Sterncode"),
        ("A02", "Primary plus additional"),
        ("A03+", "Cross star additional"),
        ("A04", "Two primary codes"),
        ("A05", "Two primary codes"),
    ]


def test_skips_exact_duplicate_rows(tmp_path: Path) -> None:
    path = tmp_path / "icd.txt"
    path.write_text(
        "\n".join(
            [
                "1|1|0|A00||||Cholera",
                "1|1|0|A00||||Cholera",
                "1|2|0|A00||||Cholera",
            ]
        )
        + "\n",
        encoding="latin-1",
    )

    entries = parse_icd_file(str(path))

    assert len(entries) == 1
    assert entries[0].icd_code == "A00"
    assert entries[0].term == "Cholera"


def test_keeps_same_code_with_different_terms(tmp_path: Path) -> None:
    path = tmp_path / "icd.txt"
    path.write_text(
        "\n".join(
            [
                "1|1|0|F60.31||||Borderline-Persönlichkeitsstörung",
                "1|2|0|F60.31||||Psychisches Borderline-Syndrom",
            ]
        )
        + "\n",
        encoding="latin-1",
    )

    entries = parse_icd_file(str(path))

    assert [(entry.icd_code, entry.term) for entry in entries] == [
        ("F60.31", "Borderline-Persönlichkeitsstörung"),
        ("F60.31", "Psychisches Borderline-Syndrom"),
    ]


def test_skips_malformed_and_unusable_rows(tmp_path: Path) -> None:
    path = tmp_path / "icd.txt"
    path.write_text(
        "\n".join(
            [
                "",  # blank
                "not|enough|fields",
                "0|1|0|A00||||Reference row",  # coding type 0
                "9|1|0|A00||||Unsupported row",  # unknown coding type
                "5|1|0||||||",  # no usable additional code
                "1|1|0||||||",  # no icd_code and text
                "1|1|0|A02||||",  # no text
                "1|1|0|A00||||Cholera",
            ]
        )
        + "\n",
        encoding="latin-1",
    )

    entries = parse_icd_file(str(path))

    assert len(entries) == 1
    assert entries[0].icd_code == "A00"
    assert entries[0].term == "Cholera"


def test_returns_ingestion_report_with_corrupted_lines(tmp_path: Path) -> None:
    path = tmp_path / "icd.txt"
    path.write_text(
        "\n".join(
            [
                "not|enough|fields",
                "9|1|0|A00||||Unsupported row",
                "1|1|0|A02||||",
                "1|1|0|A00||||Cholera",
            ]
        )
        + "\n",
        encoding="latin-1",
    )

    result = parse_icd_file_with_report(str(path))

    assert [(entry.icd_code, entry.term) for entry in result.entries] == [
        ("A00", "Cholera")
    ]
    assert result.report.file_path == str(path)
    assert result.report.ingested_rows == 1
    assert result.report.corrupted_line_count == 3
    assert [
        (line.line_number, line.reason, line.raw_line)
        for line in result.report.corrupted_lines
    ] == [
        (1, "invalid_field_count", "not|enough|fields"),
        (2, "unsupported_coding_type", "9|1|0|A00||||Unsupported row"),
        (3, "missing_text", "1|1|0|A02||||"),
    ]


def test_logs_corrupted_lines_and_summary(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    path = tmp_path / "icd.txt"
    path.write_text(
        "\n".join(
            [
                "not|enough|fields",
                "1|1|0|A00||||Cholera",
            ]
        )
        + "\n",
        encoding="latin-1",
    )

    caplog.set_level(logging.INFO)

    parse_icd_file_with_report(str(path))

    warning_records = [
        record
        for record in caplog.records
        if record.message == "Skipping corrupted ICD row"
    ]
    assert len(warning_records) == 1
    assert warning_records[0].file_path == str(path)
    assert warning_records[0].line_number == 1
    assert warning_records[0].reason == "invalid_field_count"
    assert warning_records[0].raw_line == "not|enough|fields"

    info_records = [
        record
        for record in caplog.records
        if record.message == "Completed ICD ingestion"
    ]
    assert len(info_records) == 1
    assert info_records[0].file_path == str(path)
    assert info_records[0].ingested_rows == 1
    assert info_records[0].corrupted_line_count == 1
