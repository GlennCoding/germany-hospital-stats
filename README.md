# German Hospital Statistics Platform

A university project for analyzing and visualizing German hospital data. The system ingests publicly available hospital quality reports published by German hospitals, enriches them with ICD-10 diagnosis codes and OPS procedure codes, and exposes the data through a REST API.

> **Note:** The `data_sets/` folder is nearly empty in this repository. The raw XML hospital reports, ICD, and OPS classification files are too large to commit to git. You will need to source and place them manually — see the ingestion docs for details.

---

## What this system does

- Parses multi-year German hospital quality reports (XML → JSON → database)
- Geocodes hospital addresses using the Google Maps API and stores them with PostGIS
- Stores yearly snapshots of hospitals and their departments
- Links departments to ICD-10 diagnosis codes and OPS procedure codes
- Provides a REST API for querying hospitals, departments, diagnoses, procedures, and statistics — including geospatial queries (nearest hospitals, radius search)

---

## Architecture

```
data-science/
├── backend/       # FastAPI REST API (hospitals, departments, diagnoses, procedures)
├── ingestion/     # Data pipeline (hospital reports, ICD codes, OPS codes)
├── shared/        # SQLAlchemy models, database setup, config
├── frontend/      # (planned — not yet implemented)
├── alembic/       # Database migration scripts
└── data_sets/     # Raw and converted data files (largely empty — files too large for git)
```

**Tech stack:**
- Python 3.12, FastAPI, SQLAlchemy 2.0 (async), Pydantic v2
- PostgreSQL 18 + PostGIS (geospatial queries)
- Alembic (migrations), UV (package manager)
- Docker Compose for local services

---

## Prerequisites

- [Docker](https://www.docker.com/) and Docker Compose
- [UV](https://github.com/astral-sh/uv) (Python package manager)
- A Google Maps API key (for geocoding hospital addresses)

---

## Setup & Running

### 1. Environment configuration

Copy the example env and fill in your values:

```bash
cp .env.example .env
```

Key variables:

| Variable | Description |
|---|---|
| `DATABASE_USER` | PostgreSQL username |
| `DATABASE_PASSWORD` | PostgreSQL password |
| `DB_NAME` | Database name |
| `DATABASE_PORT` | Host-exposed port (default: `5433`) |
| `GOOGLE_MAPS_API_KEY` | Required for hospital geocoding |
| `DB_HOST_ASYNC_CONNECTION` | Hostname for async DB driver (use `database` inside Docker) |

### 2. Start the database

```bash
docker compose up -d
```

This starts:
- **PostgreSQL + PostGIS** on port `5433`
- **PgAdmin 4** on port `5050` (login: `admin@admin.com` / `admin`)
- **FastAPI backend** on port `8000` (with live reload)

### 3. Run database migrations

```bash
alembic upgrade head
```

### 4. Run data ingestion

Ingestions must be run in this order — hospital data first, then lookup codes.

**Hospital reports** (reads from `data_sets/hospital_report/json/`):
```bash
python -m ingestion.HostpitalReportIngestion
```

**ICD-10 diagnosis codes** (reads from `data_sets/icd/`):
```bash
uv run -m ingestion.icd.main
```

**OPS procedure codes** (reads from `data_sets/ops/`):
```bash
uv run -m ingestion.ops.main
```

### 5. Start the API (standalone, without Docker)

```bash
uv run -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```

API docs are available at [http://localhost:8000/docs](http://localhost:8000/docs).

### 6. Run tests

```bash
uv run --python 3.12 pytest
```

---

## API overview

| Prefix | Description |
|---|---|
| `/hospitals` | Search, filter, and retrieve hospitals; geospatial queries (nearest, radius); trend data |
| `/departments` | Department data per hospital and year |
| `/diagnoses` | ICD-10 diagnosis codes and terms |
| `/procedures` | OPS procedure codes and terms |
| `/statistics` | Aggregated hospital statistics |

Full interactive docs: [http://localhost:8000/docs](http://localhost:8000/docs)
