# Backend

FastAPI REST API that exposes hospital data for consumption by the frontend (or any HTTP client). All database access is async via `asyncpg`.

Interactive API docs are served at [http://localhost:8000/docs](http://localhost:8000/docs) when the server is running.

---

## Running

**Via Docker Compose** (recommended — includes live reload):

```bash
docker compose up
```

**Standalone:**

```bash
uv run -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```

---

## Structure

The backend follows a layered module pattern. Each domain is a self-contained folder:

```
backend/
├── main.py          # FastAPI app creation, middleware, lifespan
├── routes.py        # Aggregates all module routers
└── modules/
    ├── hospital/    # Hospital search, geo-queries, yearly data, trends
    ├── department/  # Department data per hospital and year
    ├── diagnosis/   # ICD-10 codes and terms
    ├── procedure/   # OPS procedure codes and terms
    └── statistics/  # Aggregated statistics
```

Each module contains:

| File              | Role                                                  |
| ----------------- | ----------------------------------------------------- |
| `router.py`       | FastAPI route definitions and request/response types  |
| `service.py`      | Business logic — orchestrates calls to the repository |
| `repository.py`   | Database queries (SQLAlchemy async)                   |
| `dependencies.py` | FastAPI `Depends()` wiring                            |
| `types/`          | Pydantic response models (DTOs)                       |
| `exceptions.py`   | Module-specific HTTP exceptions                       |

---

## API reference

### Hospitals `/hospitals`

| Method | Path                 | Description                                     |
| ------ | -------------------- | ----------------------------------------------- |
| GET    | `/`                  | All hospitals (lightweight — for map rendering) |
| GET    | `/search`            | Full-text search by name, town, or postal code  |
| GET    | `/years`             | List of years available in the dataset          |
| GET    | `/geo/nearest`       | Nearest hospitals to a lat/lon point            |
| GET    | `/geo/radius`        | Hospitals within a given radius (km)            |
| GET    | `/{id}`              | Hospital detail                                 |
| GET    | `/{id}/years`        | All yearly snapshots for a hospital             |
| GET    | `/{id}/years/latest` | Most recent yearly snapshot                     |
| GET    | `/{id}/years/{year}` | Snapshot for a specific year                    |
| GET    | `/{id}/trend`        | Time-series trend (beds, cases across years)    |

### Departments `/departments`

Department data scoped to a hospital and optionally a year.

### Diagnoses `/diagnoses`

ICD-10 code lookup and term search.

### Procedures `/procedures`

OPS procedure code lookup and term search.

### Statistics `/statistics`

Aggregated hospital-level statistics.
