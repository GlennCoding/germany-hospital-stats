import uuid
from pydantic import BaseModel, Field


class ICD_Terms(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    term: str
    icd_code: str


def parse_icd_file(filepath: str) -> list[ICD_Terms]:
    """Parse the ICD-10-GM alphabetical index pipe-delimited file."""
    results: list[ICD_Terms] = []

    with open(filepath, "r", encoding="latin-1") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue

            fields = line.split("|")
            if len(fields) != 8:
                continue

            coding_type = fields[0].strip()
            # field indices:  0=type, 1=nr, 2=print, 3=primary1, 4=star, 5=additional, 6=primary2, 7=text
            primary_code_1 = fields[3].strip()
            star_code = fields[4].strip()
            additional_code = fields[5].strip()
            primary_code_2 = fields[6].strip()
            text = fields[7].strip()

            # Type 0 = reference-only rows (no code) → skip
            if coding_type == "0":
                continue

            # Determine the ICD code(s) based on coding type
            match coding_type:
                case "1":
                    # Single primary code
                    icd_code = primary_code_1
                case "2":
                    # Cross + star code → combine
                    icd_code = f"{primary_code_1} {star_code}"
                case "3":
                    # Primary + additional (!) code
                    icd_code = f"{primary_code_1} {additional_code}"
                case "4":
                    # Cross + star + additional
                    icd_code = f"{primary_code_1} {star_code} {additional_code}"
                case "5":
                    # Additional code only
                    icd_code = additional_code
                case "6":
                    # Two primary codes
                    icd_code = f"{primary_code_1} {primary_code_2}"
                case _:
                    continue

            if not icd_code:
                continue

            results.append(ICD_Terms(term=text, icd_code=icd_code))

    return results


if __name__ == "__main__":
    FILE_PATH = "./source/icd10gm2026alpha_edvtxt_20250926.txt"

    entries = parse_icd_file(FILE_PATH)

    print(f"Parsed {len(entries)} ICD terms.\n")
    for entry in entries:
        print(f"  ID: {entry.id}")
        print(f"  Code: {entry.icd_code}")
        print(f"  Term: {entry.term}")
        print()
