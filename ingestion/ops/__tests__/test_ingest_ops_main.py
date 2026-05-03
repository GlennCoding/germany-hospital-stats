from __future__ import annotations

from pathlib import Path

from ingestion.ops.main import parse_ops_file


def test_parses_success_cases(tmp_path: Path) -> None:
    path = tmp_path / "ops.txt"
    path.write_text(
        "\n".join(
            [
                "0|0|||No keys",
                "1|0|1-11a.1a||One key",
                "2|0|2-22a.2a|3-33a.3a|Two keys",
            ]
        )
        + "\n",
        encoding="utf-8",
    )

    entries = parse_ops_file(str(path))

    assert len(entries) == 3
    assert [(entry.ops_code, entry.term) for entry in entries] == [
        ("1-11a.1a", "One key"),
        ("2-22a.2a", "Two keys"),
        ("3-33a.3a", "Two keys"),
    ]


def test_skips_exact_duplicate_rows(tmp_path: Path) -> None:
    path = tmp_path / "ops.txt"
    path.write_text(
        "\n".join(
            [
                "1|0|1-11a.1a||Operation",
                "1|0|1-11a.1a||Operation",
                "1|1|1-11a.1a||Operation",
            ]
        )
        + "\n",
        encoding="utf-8",
    )

    entries = parse_ops_file(str(path))

    assert len(entries) == 1
    assert entries[0].ops_code == "1-11a.1a"
    assert entries[0].term == "Operation"


def test_keeps_same_code_with_different_terms(tmp_path: Path) -> None:
    path = tmp_path / "ops.txt"
    path.write_text(
        "\n".join(
            [
                "1|0|1-11a.1a||Operations Synonym 1",
                "1|0|1-11a.1a||Operations Synonym 2",
            ]
        )
        + "\n",
        encoding="utf-8",
    )

    entries = parse_ops_file(str(path))

    assert [(entry.ops_code, entry.term) for entry in entries] == [
        ("1-11a.1a", "Operations Synonym 1"),
        ("1-11a.1a", "Operations Synonym 2"),
    ]


def test_replaces_umlauts_in_term(tmp_path: Path) -> None:
    path = tmp_path / "ops.txt"
    path.write_text(
        "1|0|5-500||Äußere Überprüfung mit Öffnung und Spülung\n",
        encoding="utf-8",
    )

    entries = parse_ops_file(str(path))

    assert len(entries) == 1
    assert entries[0].term == "Aeussere Ueberpruefung mit Oeffnung und Spuelung"


def test_skips_malformed_and_unusable_rows(tmp_path: Path) -> None:
    path = tmp_path / "ops.txt"
    path.write_text(
        "\n".join(
            [
                "",  # blank
                "not|enough|fields",
                "0|0|1-11a.1a||Operation 1",  # coding type 0
                "3|0|2-22a.2a||Operation 2",  # unknown coding type
                "1|0|3-33a.3a||",  # no text
                "1|0|||Operation 4",  # no ops_code, but with text
                "1|0|4-44a.4a||Operation 5",
            ]
        )
        + "\n",
        encoding="utf-8",
    )

    entries = parse_ops_file(str(path))

    assert len(entries) == 1
    assert entries[0].ops_code == "4-44a.4a"
    assert entries[0].term == "Operation 5"
