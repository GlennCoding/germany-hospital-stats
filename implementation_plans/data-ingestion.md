# Hypothesis Plan

- Create DB
  - Create model schemas
- Ingest hospital JSON data to DuckDB
- Ingest

Model Schemas:

- Hospitals
  - id
  - name
- Departments
  - id
  - name
  - hospital_id
- Diagnoses
  - id
  - icd_code
  - hospital_id
  - description
- Procedures
  - id
  - ops_code
  - hospital_id
  - description

# Ingestion Steps:

- Ingest Hospital
- Ingest Departments
- Ingest Diagnoses
  - Ingest hospital_id from hospital JSON Data
- Ingest Procedures
  - Ingest hospital_id from hospital JSON Data

# Project Steps

- Install DuckDB & in memory DB for tests
- Write test cases for ingestion
  - create test data -> JSON & .txt file
    - normal data set
    - corrupted data set
    - duplicate entry
    - overlapping data set
    - dataset with same entries but different values (e.g. hospital with same)
  - implement each test case
