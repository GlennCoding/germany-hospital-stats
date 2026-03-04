#!/usr/bin/env python3
"""Convert hospital quality report XML files into JSON using xmltodict."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

try:
    import xmltodict
except ModuleNotFoundError:
    xmltodict = None


DEFAULT_XML_NAME = "260100034-771321000-2020-das.xml"


class InputReadError(Exception):
    """Raised when the input XML file cannot be read."""


class XmlParseError(Exception):
    """Raised when XML parsing fails."""


class OutputWriteError(Exception):
    """Raised when writing JSON output fails."""


def parse_args() -> argparse.Namespace:
    script_dir = Path(__file__).resolve().parent
    default_input = script_dir / DEFAULT_XML_NAME

    parser = argparse.ArgumentParser(
        description="Parse an XML file with xmltodict and write it as JSON."
    )
    parser.add_argument(
        "-i",
        "--input",
        type=Path,
        default=default_input,
        help=f"Path to input XML file (default: {default_input})",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=None,
        help="Path to output JSON file (default: input path with .json suffix)",
    )
    parser.add_argument(
        "--compact",
        action="store_true",
        help="Write minified JSON without indentation.",
    )
    return parser.parse_args()


def convert_xml_to_json(
    input_path: Path, output_path: Path, compact: bool = False
) -> None:
    if xmltodict is None:
        raise ModuleNotFoundError("xmltodict is not installed")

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
            dump_kwargs = {"ensure_ascii": False}
            if compact:
                dump_kwargs["separators"] = (",", ":")
            else:
                dump_kwargs["indent"] = 2
            json.dump(parsed_data, json_file, **dump_kwargs)
            json_file.write("\n")
    except OSError as exc:
        raise OutputWriteError(
            f"Could not write JSON output '{output_path}': {exc}"
        ) from exc


def main() -> int:
    args = parse_args()
    input_path = args.input.expanduser()
    output_path = (
        args.output.expanduser() if args.output else input_path.with_suffix(".json")
    )

    if not input_path.exists():
        print(f"Input file not found: {input_path}", file=sys.stderr)
        return 1

    if not input_path.is_file():
        print(f"Input path is not a file: {input_path}", file=sys.stderr)
        return 1

    if xmltodict is None:
        print(
            "Missing dependency: 'xmltodict' is not installed. "
            "Install it with: python3 -m pip install xmltodict",
            file=sys.stderr,
        )
        return 2

    try:
        convert_xml_to_json(
            input_path=input_path, output_path=output_path, compact=args.compact
        )
    except InputReadError as exc:
        print(exc, file=sys.stderr)
        return 5
    except XmlParseError as exc:
        print(exc, file=sys.stderr)
        return 3
    except OutputWriteError as exc:
        print(exc, file=sys.stderr)
        return 4

    print(f"Wrote JSON to: {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
