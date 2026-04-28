# Shared

Common code used by both the `ingestion` and `backend` packages. Nothing here is business logic — it is infrastructure: database connection setup, ORM models, and configuration.

---

## Contents

### `config.py`

Pydantic `BaseSettings` class that reads environment variables (and the `.env` file). Both the backend and ingestion pipelines import settings from here.

Key settings exposed:

| Setting | Env variable |
|---|---|
| DB connection URL (sync) | `DATABASE_USER`, `DATABASE_PASSWORD`, `DB_HOST`, `DB_NAME`, `DATABASE_PORT` |
| DB connection URL (async) | `DB_HOST_ASYNC_CONNECTION`, `DB_PORT_ASYNC_CONNECTION` |
| Google Maps API key | `GOOGLE_MAPS_API_KEY` |
| Environment | `ENVIRONMENT` |

---

### `database.py`

Creates two SQLAlchemy engines and session factories:

- **Async engine** (`asyncpg` driver) — used by the FastAPI backend for non-blocking request handling
- **Sync engine** (`psycopg2` driver) — used by the ingestion pipelines

Both are configured from `config.py` and share the same underlying PostgreSQL database.

---

### `models/`

All SQLAlchemy ORM models. These define the database schema and are used by Alembic to generate migrations.

| Model file | Table | Description |
|---|---|---|
| `hospital_model.py` | `hospital` | Core hospital entity (IK number as stable identifier) |
| `hospital_year_model.py` | `hospital_year` | Yearly snapshot of a hospital (beds, cases, address, PostGIS location) |
| `department_model.py` | `department` | Department belonging to a hospital |
| `department_year_model.py` | `department_year` | Yearly snapshot of a department |
| `department_diagnosis_year_model.py` | `department_diagnosis_year` | Junction: department + ICD-10 diagnosis + year |
| `department_procedure_year_model.py` | `department_procedure_year` | Junction: department + OPS procedure + year |
| `diagnosis_model.py` | `diagnosis` | ICD-10 code |
| `diagnosis_term_model.py` | `diagnosis_term` | Human-readable term for an ICD-10 code |
| `procedure_model.py` | `procedure` | OPS procedure code |
| `procedure_term_model.py` | `procedure_term` | Human-readable term for an OPS code |
| `ingestion_log_model.py` | `ingestion_log` | Audit log for each ingestion run |
| `ingestion_error_model.py` | `ingestion_error` | Detailed error records from failed ingestion items |

---

### `sql/`

Raw SQL scripts applied once during initial setup (not managed by Alembic):

- `add_postgis.sql` — enables the PostGIS extension on the database
- `trigger.sql` — trigger that auto-populates the PostGIS `geography` column from `lat`/`lon` fields on `hospital_year`

---

## Schema overview

```
hospital ──< hospital_year
hospital ──< department ──< department_year
                             department_year ──< department_diagnosis_year >── diagnosis ──< diagnosis_term
                             department_year ──< department_procedure_year >── procedure ──< procedure_term
```

All yearly snapshot tables carry a `year` integer column so historical data is preserved across ingestion runs.
