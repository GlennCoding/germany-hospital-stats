# Ingestion

This package contains three independent data pipelines that populate the database from raw source files. Each pipeline can be run standalone and is idempotent — re-running will not create duplicate records.

---

## Pipelines

### 1. Hospital Reports (`hospital_report/`)

Ingests German hospital quality reports published annually by hospitals. The source files are XML, which are first converted to JSON and then processed.

**Source:** `data_sets/hospital_report/json/` (converted from raw XML in `data_sets/hospital_report/raw/`)

**What it does:**
- Loads all JSON hospital reports across multiple years (2008–2024)
- Validates each file against a year-specific DTO schema (the XML format changed over the years)
- Extracts hospital metadata, address, and department structure
- Geocodes addresses via the Google Maps API and stores lat/lon + PostGIS geography
- Writes hospitals, yearly hospital snapshots, departments, and yearly department snapshots to the database
- Logs each ingestion run and any errors to `ingestion_log` / `ingestion_error` tables

**Run:**
```bash
python -m ingestion.HostpitalReportIngestion
```

**Key files:**
```
hospital_report/
├── HostpitalReportIngestion.py   # Main orchestration class
├── exceptions.py                 # ValidationError, MappingError, DatabaseError
├── mappers/                      # Convert raw JSON fields to domain DTOs
├── types/dto/                    # Year-specific DTO definitions
└── utils/
    ├── geocoding.py              # Google Maps API calls
    ├── adress_from_dto.py        # Address extraction logic
    ├── generate_file_hash.py     # Deduplication via file hash
    └── dto_versioning.py         # Selects the correct DTO for a given year
```

---

### 2. ICD-10 Diagnosis Codes (`icd/`)

Ingests the German ICD-10-GM classification (diagnosis codes and their human-readable terms) from the official BfArM text file.

**Source:** `data_sets/icd/icd10gm<year>alpha_edvtxt_<date>.txt`

**File format:** Pipe-delimited (`|`), 8 fields per line:
```
type | nr | print | primary1 | star | additional | primary2 | text
```

Six coding types are handled, each with a different combination of primary code fields.

**What it does:**
- Parses the text file line by line
- Maps each line to an `ICD_Term_Entity` (icd_code, term)
- Deduplicates entries before insert
- Inserts into the `diagnosis_term` table

**Run:**
```bash
uv run -m ingestion.icd.main
```

**Key files:**
```
icd/
├── main.py                      # Entry point — reads file, runs pipeline
├── entities.py                  # ICD_Term_Entity dataclass
└── ingest_entities_into_db.py   # Database insert logic
```

---

### 3. OPS Procedure Codes (`ops/`)

Ingests the German OPS (Operationen- und Prozedurenschlüssel) classification — procedure codes and their terms — from the official BfArM text file.

**Source:** `data_sets/ops/ops<year>alpha_edvtxt_<date>.txt`

**File format:** Pipe-delimited (`|`), 5 fields per line:
```
type | BfArM-nr | primary1 | primary2 | text
```

Two coding types: single code (primary1 only) or dual code (primary1 + primary2 combined).

**What it does:**
- Parses the text file line by line
- Maps each line to an `OPS_Term_Entity` (ops_code, term)
- Deduplicates entries before insert
- Inserts into the `procedure_term` table

**Run:**
```bash
uv run -m ingestion.ops.main
```

**Key files:**
```
ops/
├── main.py                      # Entry point — reads file, runs pipeline
├── entities.py                  # OPS_Term_Entity dataclass
└── ingest_entities_into_db.py   # Database insert logic
```

---

## Recommended ingestion order

Run pipelines in this sequence so foreign key dependencies are satisfied:

1. `ingestion.icd.main` — populates diagnosis terms
2. `ingestion.ops.main` — populates procedure terms
3. `ingestion.HostpitalReportIngestion` — links departments to diagnoses/procedures

---

## Error handling

- The hospital report ingestion writes structured error records to the `ingestion_error` table, so failures can be reviewed without re-running from scratch.
- ICD and OPS ingestions fail fast on unexpected file formats and log to stdout.
