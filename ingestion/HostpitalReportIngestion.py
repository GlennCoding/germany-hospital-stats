import json
from pathlib import Path
import sys

from sqlalchemy.orm import Session

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from shared.models.hospital_model import Hospital
from shared.models.hospital_year_model import Hospital_Year
from shared.models.department_model import Department
from shared.models.department_year_model import Department_Year
from shared.models.procedure_model import Procedure
from shared.models.diagnosis_model import Diagnosis
from shared.models.department_procedure_year_model import Department_Procedure_Year
from shared.models.department_diagnosis_year_model import Department_Diagnosis_Year



from ingestion.types.hopsital_report_dto import HospitalReportDTO
from ingestion.utils.mappers import (
    map_hospital_report_entity_to_db_models,
    map_hospital_report_dto_to_entity,
)
from shared.database import get_sync_db

BASE_DIR = Path(__file__).resolve().parent
FILE_PATH = BASE_DIR / "ingest/261320010-772895000-2022-xml.json"


class HostpitalReportIngestion:
    def __init__(self, file_path, db: Session):
        self.db = db

        self.file = Path(file_path)
        self.file_name = self.file.name
        self.hospital_report_dto = self._load_json()


# helper methods:
    def _load_json(self):
        try:
            with self.file.open() as f:
                return json.load(f)
        except Exception as e:
            raise RuntimeError(f"Can't load JSON: {e}")

    def _validate(self, hospital_source_data) -> HospitalReportDTO:
        return HospitalReportDTO.model_validate(hospital_source_data)

    def _extract_year(self, file_name: str) -> int:
        return int(file_name.split("-")[2])

    # ingest hospital
    def _ingest_hospital(self, hospital_model: Hospital) -> Hospital:
        existing = (
            self.db.query(Hospital)
            .filter(Hospital.ik_number == hospital_model.ik_number)
            .first()
        )
        if existing:
            return existing
        self.db.add(hospital_model)
        self.db.flush()
        return hospital_model

    def _ingest_hospital_year(self, hospital_year_model: Hospital_Year, hospital_id: int) -> Hospital_Year | None:
        existing = (
            self.db.query(Hospital_Year)
            .filter(
                Hospital_Year.hospital_id == hospital_id,
                Hospital_Year.year == hospital_year_model.year,
            )
            .first()
        )
        if existing:
            print(f"Hospital_Year already exists: hospital_id={hospital_id}, year={hospital_year_model.year}")
            return existing
        hospital_year_model.hospital_id = hospital_id
        self.db.add(hospital_year_model)
        self.db.flush()
        return hospital_year_model

    def _ingest_department(self, department_model: Department, hospital_id: int) -> Department:
        existing = (
            self.db.query(Department)
            .filter(
                Department.hospital_id == hospital_id,
                Department.classification_number == department_model.classification_number,
            )
            .first()
        )
        if existing:
            return existing
        department_model.hospital_id = hospital_id
        self.db.add(department_model)
        self.db.flush()
        return department_model

    def _ingest_department_year(self, department_year_model: Department_Year, department_id: int) -> Department_Year | None:
        existing = (
            self.db.query(Department_Year)
            .filter(
                Department_Year.department_id == department_id,
                Department_Year.year == department_year_model.year,
            )
            .first()
        )
        if existing:
            print(f"Department_Year already exists: department_id={department_id}, year={department_year_model.year}")
            return existing
        department_year_model.department_id = department_id
        self.db.add(department_year_model)
        self.db.flush()
        return department_year_model

    def _ingest_diagnosis(self, diagnosis_model: Diagnosis) -> Diagnosis:
        existing = (
            self.db.query(Diagnosis)
            .filter(Diagnosis.icd_code == diagnosis_model.icd_code)
            .first()
        )
        if existing:
            return existing
        self.db.add(diagnosis_model)
        self.db.flush()
        return diagnosis_model

    def _ingest_diagnoses(self, diagnosis_pairs: list[tuple[Diagnosis, Department_Diagnosis_Year]], department_year_id: int) -> None:
        for diagnosis_model, mapping in diagnosis_pairs:
            diagnosis_model = self._ingest_diagnosis(diagnosis_model)
            mapping.department_year_id = department_year_id
            mapping.diagnosis_id = diagnosis_model.id
            self.db.add(mapping)

    def _ingest_procedure(self, procedure_model: Procedure) -> Procedure:
        existing = (
            self.db.query(Procedure)
            .filter(Procedure.ops_code == procedure_model.ops_code)
            .first()
        )
        if existing:
            return existing
        self.db.add(procedure_model)
        self.db.flush()
        return procedure_model


    def _ingest_procedures(self, procedure_pairs: list[tuple[Procedure, Department_Procedure_Year]], department_year_id: int) -> None:
        for procedure_model, mapping in procedure_pairs:
            procedure_model = self._ingest_procedure(procedure_model)
            mapping.department_year_id = department_year_id
            mapping.procedure_id = procedure_model.id
            self.db.add(mapping)


    def _ingest(self, hospital_entity):
        hospital_model, hospital_year_model, dept_tuples = map_hospital_report_entity_to_db_models(
            hospital_entity
        )

        hospital_model = self._ingest_hospital(hospital_model)
        self._ingest_hospital_year(hospital_year_model, hospital_id=hospital_model.id)

        for department_model, department_year_model, diagnosis_pairs, procedure_pairs in dept_tuples:
            department_model = self._ingest_department(department_model, hospital_id=hospital_model.id)
            department_year_model = self._ingest_department_year(department_year_model, department_id=department_model.id)
            self._ingest_diagnoses(diagnosis_pairs, department_year_id=department_year_model.id)
            self._ingest_procedures(procedure_pairs, department_year_id=department_year_model.id)

        self.db.commit()

    def start(self):
        try:
            validated_hospital_dto = self._validate(self.hospital_report_dto)
            print("Hospital Report DtO::::", validated_hospital_dto)
            hopsital_report_year = self._extract_year(self.file_name)
            hospital_report_entity = map_hospital_report_dto_to_entity(
                validated_hospital_dto, hopsital_report_year
            )
            self._ingest(hospital_report_entity)
        except Exception as e:
            print("Hospital ingestion failed", e)
            self.db.rollback()


def main() -> None:
    db = get_sync_db()
    try:
        hospital_report_injection = HostpitalReportIngestion(FILE_PATH, db)
        hospital_report_injection.start()
    finally:
        db.close()


if __name__ == "__main__":
    main()
