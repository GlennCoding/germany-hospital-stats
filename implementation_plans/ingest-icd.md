Model:
- ICD_Terms
  - id
  - term
  - icd_code

Entity:
- IcdTermEntity
  - 

Procedure:
- Put icd text file into source folder
- IcdIngestion
  - loads icd text file
  - handles one batch, reading line by line (200 lines)
    - logic to read out icd code & term
    - if double -> idempotent
    - if corrupted -> skip, log error with full line
    - if duplicate icd code but different -> add it as separate entry (because synonyms)
  - graceful shutdown
    - log if program ends in the middle