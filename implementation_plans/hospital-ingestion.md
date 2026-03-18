# What to do:
- Get hospital data-set type
- Get internal entity type

- Load & validate
- Write mapper function (transform) with parameterr of hospital type and maps it to entity type
- Write function to ingest hospital into DB

# Types
Hospital data-set type:
- Qualitaetsbericht
  - Krankenhaus
    - Mehrere_Standorte
      - Krankenhauskontaktdaten
        - **Name**
        - **IK**
        - Kontakt_Zugang
          - **Strasse**
          - **Hausnummer**
          - **Postleitzahl**
          - **Ort**
          - **URL_Zugang**
        - Telefon
          - **Vorwahl**
          - **Rufnummer**
        - **Email**
  - Organisationseinheiten_Fachabteilungen
    - Organisationseinheit_Fachabteilung -> List[] of Objects
      - Gliederungsnummer
      - Name
      - Prozeduren
        - Verpflichtende_Angabe
          - Prozedur -> List[] of Objects
            - **OPS_301** -> string
            - **Anzahl** -> string?
      - Hauptdiagnosen
        - Hauptdiagnose -> List[] of Objects
          - **ICD_10** -> string
          - **Fallzahl** -> string?

- contained in file name: year

Entity:
- Hospital
  - name
  - ik
  - year
  - street
  - house_number
  - postal_code
  - town
  - phone_number
  - website_url
  - email
  - departments -> List[Department]

- Department
  - classification_number
  - name
  - diagnoses -> List[Diagnosis]
  - procedures -> List[Procedure]

- Diagnosis
  - icd_code
  - case_amount

- Procedure
  - ops_code
  - case_amount


- Year information: Included in file name