from __future__ import annotations

import logging
from pathlib import Path

import pytest

from ingestion.icd.main import parse_icd_file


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
        encoding="utf-8",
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
        encoding="utf-8",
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
        encoding="utf-8",
    )

    entries = parse_icd_file(str(path))

    assert [(entry.icd_code, entry.term) for entry in entries] == [
        ("F60.31", "Borderline-Persoenlichkeitsstoerung"),
        ("F60.31", "Psychisches Borderline-Syndrom"),
    ]


def test_replaces_umlauts_in_term(tmp_path: Path) -> None:
    path = tmp_path / "icd.txt"
    path.write_text(
        "1|1|0|A01||||Ärztliche Überprüfung für Übelkeit und Müdigkeit\n",
        encoding="utf-8",
    )

    entries = parse_icd_file(str(path))

    assert len(entries) == 1
    assert entries[0].term == "Aerztliche Ueberpruefung fuer Uebelkeit und Muedigkeit"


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
        encoding="utf-8",
    )

    entries = parse_icd_file(str(path))

    assert len(entries) == 1
    assert entries[0].icd_code == "A00"
    assert entries[0].term == "Cholera"
