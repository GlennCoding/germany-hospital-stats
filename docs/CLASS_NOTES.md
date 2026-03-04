# 27.02
- Q: Where to get Klassentext/Vorzugsbezeichnung from?
  - Currently we only have a lot of synonyms
- Q: Should we split up our ICD data to ICD and ICDLabels table
- Q: Should we creat an ingestion job with plain python or use FastAPI? -> When would FastAPI make more sense?
- Q: How to design the log tables? Should we have two tables for ingestion_job & ingestion_step?

```
ingestion_job
├── id
├── file_name
├── file_type (hospital | diagnosis_labels | procedure_labels)
├── status (running | completed | failed)
├── started_at
└── completed_at
ingestion_step
├── id
├── job_id → FK to ingestion_job
├── step_name (hospitals | departments | diagnoses | procedures | diagnosis_labels | procedure_labels)
├── status (pending | running | completed | failed)
├── records_ingested
├── error_message
├── started_at
└── completed_at
```