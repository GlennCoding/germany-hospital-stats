# German Hospital Statistics Platform

<div align="center"><img src="assets/feature-overview.jpg" /></div>

A university project for analyzing and visualizing German hospital data. The system ingests publicly available hospital quality reports published by German hospitals, enriches them with ICD-10 diagnosis codes and OPS procedure codes, and exposes the data through a REST API.

> **Note:** The `data_sets/` folder is nearly empty in this repository. The raw XML hospital reports, ICD, and OPS classification files are too large to commit to git. You will need to source and place them manually — see [ingestion/README.md](ingestion/README.md) for details.

---

## What this system does

- Parses multi-year German hospital quality reports (XML → JSON → database)
- Geocodes hospital addresses using the Google Maps API and stores them with PostGIS
- Stores yearly snapshots of hospitals and their departments
- Links departments to ICD-10 diagnosis codes and OPS procedure codes
- Provides a REST API for querying hospitals, departments, diagnoses, procedures, and statistics — including geospatial queries (nearest hospitals, radius search)

---

## Architecture

Everything runs containerised via Docker Compose. A single `docker compose up` starts all services — no manual service setup required.

```
docker compose up
  ├── api        → FastAPI backend     → localhost:8000
  ├── database   → PostgreSQL/PostGIS  → localhost:5433
  └── pgadmin    → PgAdmin 4           → localhost:5050
```

```
data-science/
├── backend/       # FastAPI REST API (hospitals, departments, diagnoses, procedures)
├── ingestion/     # Data pipelines (hospital reports, ICD codes, OPS codes)
├── shared/        # SQLAlchemy models, database setup, config
├── frontend/      # (planned — not yet implemented)
├── alembic/       # Database migration scripts
└── data_sets/     # Raw and converted data files (largely empty — files too large for git)
```

**Tech stack:**
- Python 3.12, FastAPI, SQLAlchemy 2.0 (async), Pydantic v2
- PostgreSQL 18 + PostGIS (geospatial queries)
- Alembic (migrations), UV (package manager)
- Docker Compose for orchestration

---

## Prerequisites

- [Docker](https://www.docker.com/) and Docker Compose
- [UV](https://github.com/astral-sh/uv) (Python package manager — for running ingestion scripts locally)
- A Google Maps API key (required for geocoding hospital addresses during ingestion)

---

## Setup & Running

### 1. Configure environment

```bash
cp .env.example .env
```

Then open `.env` and set your `GOOGLE_MAPS_API_KEY`. Everything else works with the defaults.

### 2. Start all services

```bash
docker compose up
```

This starts the database, the API, and PgAdmin in one go. The API is live at [http://localhost:8000](http://localhost:8000) with interactive docs at [http://localhost:8000/docs](http://localhost:8000/docs).

| Service | URL | Credentials |
|---|---|---|
| FastAPI API | [localhost:8000](http://localhost:8000) | — |
| PgAdmin | [localhost:5050](http://localhost:5050) | `admin@admin.com` / `admin` |
| PostgreSQL | `localhost:5433` | see `.env` |

### 3. Run database migrations

Only needed on first start or after pulling new migrations:

```bash
alembic upgrade head
```

### 4. Run data ingestion

Place the source files into `data_sets/` (see [ingestion/README.md](ingestion/README.md)), then run the pipelines in this order:

**ICD-10 diagnosis codes:**
```bash
uv run -m ingestion.icd.main
```

**OPS procedure codes:**
```bash
uv run -m ingestion.ops.main
```

**Hospital reports:**
```bash
python -m ingestion.HostpitalReportIngestion
```

### 5. Run tests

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
