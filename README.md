# Run ingestions

1. Start docker

```bash
docker compose up -d
```

2. Run migrations (optional)

```bash
alembic upgrade head
```

4. Run inegstion

```bash
python -m ingestion.HostpitalReportIngestion
```

5. Run tests

```bash
uv run --python 3.12 pytest
```

6. Run ingestions

OPS:
```bash
uv run -m ingestion.ops.main
```

ICD:
```bash
uv run -m ingestion.icd.main
```