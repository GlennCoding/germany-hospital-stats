"""Convert hospital quality report XML files into JSON using xmltodict."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import xmltodict


MAX_RETRIES = 3
SCRIPT_DIR = Path(__file__).resolve().parent
RAW_DIR = SCRIPT_DIR / "raw"
JSON_DIR = SCRIPT_DIR / "json"


class InputReadError(Exception):
    """Raised when the input XML file cannot be read."""


class XmlParseError(Exception):
    """Raised when XML parsing fails."""


class OutputWriteError(Exception):
    """Raised when writing JSON output fails."""


def convert_xml_to_json(input_path: Path, output_path: Path) -> None:
    try:
        xml_text = input_path.read_text(encoding="utf-8")
    except OSError as exc:
        raise InputReadError(f"Could not read XML input '{input_path}': {exc}") from exc

    try:
        parsed_data = xmltodict.parse(xml_text)
    except Exception as exc:
        raise XmlParseError(f"Could not parse XML input '{input_path}': {exc}") from exc

    try:
        with output_path.open("w", encoding="utf-8") as json_file:
            json.dump(parsed_data, json_file, ensure_ascii=False, indent=2)
            json_file.write("\n")
    except OSError as exc:
        raise OutputWriteError(
            f"Could not write JSON output '{output_path}': {exc}"
        ) from exc


def main() -> int:
    if not RAW_DIR.exists() or not RAW_DIR.is_dir():
        print(f"Raw input folder not found: {RAW_DIR}", file=sys.stderr)
        return 1

    JSON_DIR.mkdir(parents=True, exist_ok=True)

    xml_files = sorted(RAW_DIR.rglob("*-xml.xml"))

    if not xml_files:
        print(f"No files matching '*-xml.xml' found under: {RAW_DIR}")
        return 0

    failed: list[Path] = []

    for xml_path in xml_files:
        output_path = JSON_DIR / xml_path.with_suffix(".json").name
        success = False

        for attempt in range(1, MAX_RETRIES + 1):
            try:
                convert_xml_to_json(xml_path, output_path)
                print(f"[OK] {xml_path.relative_to(RAW_DIR)} -> {output_path.name}")
                success = True
                break
            except (InputReadError, XmlParseError, OutputWriteError, Exception) as exc:
                if attempt < MAX_RETRIES:
                    print(
                        f"[RETRY {attempt}/{MAX_RETRIES}] {xml_path.name}: {exc}",
                        file=sys.stderr,
                    )
                else:
                    print(
                        f"[SKIP] {xml_path.name} failed after {MAX_RETRIES} attempts: {exc}",
                        file=sys.stderr,
                    )

        if not success:
            failed.append(xml_path)

    if failed:
        print(f"\n{len(failed)} file(s) skipped due to errors:", file=sys.stderr)
        for f in failed:
            print(f"  - {f}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
