import uuid
from pydantic import BaseModel, Field


class ICD_Term_Entity(BaseModel):
    term: str
    icd_code: str


def parse_icd_file(filepath: str) -> list[ICD_Term_Entity]:
    """Parse the ICD-10-GM alphabetical index pipe-delimited file."""
    results: list[ICD_Term_Entity] = []
    seen_rows: set[tuple[str, str]] = set()

    with open(filepath, "r", encoding="latin-1") as f:
        for line in f:
            primary_codes = []
            text = None

            line = line.strip()
            if not line:
                continue

            fields = line.split("|")
            if len(fields) != 8:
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
                    continue

            if not text:
                continue
            if len(primary_codes) == 0:
                continue

            for icd_code in primary_codes:
                row_key = (icd_code, text)
                if row_key in seen_rows:
                    continue

                seen_rows.add(row_key)
                results.append(ICD_Term_Entity(icd_code=icd_code, term=text))

    return results


if __name__ == "__main__":
    FILE_PATH = "./source/icd10gm2026alpha_edvtxt_20250926.txt"

    entries = parse_icd_file(FILE_PATH)

    print(f"Parsed {len(entries)} ICD terms.\n")
    for entry in entries[:10]:
        print(f"  Code: {entry.icd_code}")
        print(f"  Term: {entry.term}")
        print()
