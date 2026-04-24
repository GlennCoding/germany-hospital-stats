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
from shared.models.ingestion_log_model import IngestionLog, IngestionStatus
from shared.models.ingestion_error_model import IngestionError
from ingestion.hospital_report.utils.generate_file_hash import generate_file_hash
from datetime import datetime, timezone
from ingestion.hospital_report.types.hopsital_report_dto import HospitalReportDTO
from ingestion.hospital_report.utils.mappers import (
    map_hospital_report_entity_to_db_models,
    map_hospital_report_dto_to_entity,
)
from shared.database import get_sync_db
from ingestion.hospital_report.exceptions import (
    MappingError,
    ValidationError,
    DatabaseError,
)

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
            raise MappingError(f"Can't load JSON: {e}")

    def _validate(self, hospital_source_data) -> HospitalReportDTO:
        try:
            return HospitalReportDTO.model_validate(hospital_source_data)
        except Exception as e:
            raise ValidationError(f"Validating Json failed: {e}")

    def _extract_year(self, file_name: str) -> int:
        try:
            return int(file_name.split("-")[2])
        except Exception as e:
            raise MappingError(
                f"Could not extract year from filename '{file_name}': {e}"
            )

    # ingest hospital
    def _ingest_hospital(self, hospital_model: Hospital) -> Hospital:
        try:
            existing = (
                self.db.query(Hospital)
                .filter(Hospital.ik_number == hospital_model.ik_number)
                .first()
            )
            if existing:
                print(f"Hospital already exists: hospital_id={existing.id}")
                return existing
            self.db.add(hospital_model)
            self.db.flush()
            return hospital_model
        except Exception as e:
            raise DatabaseError(f"failed to ingest hospital to db: {e}")

    def _ingest_hospital_year(
        self, hospital_year_model: Hospital_Year, hospital_id: int
    ) -> Hospital_Year | None:
        try:
            existing = (
                self.db.query(Hospital_Year)
                .filter(
                    Hospital_Year.hospital_id == hospital_id,
                    Hospital_Year.year == hospital_year_model.year,
                )
                .first()
            )
            if existing:
                print(
                    f"Hospital_Year already exists: hospital_id={hospital_id}, year={hospital_year_model.year}"
                )
                return existing
            hospital_year_model.hospital_id = hospital_id
            self.db.add(hospital_year_model)
            self.db.flush()
            return hospital_year_model
        except Exception as e:
            raise DatabaseError(f"failed to ingesti hospital_year to db: {e}")

    def _ingest_department(
        self, department_model: Department, hospital_id: int
    ) -> Department:
        try:
            existing = (
                self.db.query(Department)
                .filter(
                    Department.hospital_id == hospital_id,
                    Department.classification_number
                    == department_model.classification_number,
                )
                .first()
            )
            if existing:
                print(f"Department already exists: department_id={existing.id}")
                return existing
            department_model.hospital_id = hospital_id
            self.db.add(department_model)
            self.db.flush()
            return department_model
        except Exception as e:
            raise DatabaseError(f"failed to ingest department to db: {e}")

    def _ingest_department_year(
        self, department_year_model: Department_Year, department_id: int
    ) -> Department_Year | None:
        try:
            existing = (
                self.db.query(Department_Year)
                .filter(
                    Department_Year.department_id == department_id,
                    Department_Year.year == department_year_model.year,
                )
                .first()
            )
            if existing:
                print(
                    f"Department_Year already exists: department_id={department_id}, year={department_year_model.year}"
                )
                return existing
            department_year_model.department_id = department_id
            self.db.add(department_year_model)
            self.db.flush()
            return department_year_model
        except Exception as e:
            raise DatabaseError(f"failed to ingest department_year to db: {e}")

    def _ingest_diagnosis(self, diagnosis_model: Diagnosis) -> Diagnosis:
        try:
            existing = (
                self.db.query(Diagnosis)
                .filter(Diagnosis.icd_code == diagnosis_model.icd_code)
                .first()
            )
            if existing:
                print(f"Diagnosis already exists: diagnosis_id={existing.id}")
                return existing
            self.db.add(diagnosis_model)
            self.db.flush()
            return diagnosis_model
        except Exception as e:
            raise DatabaseError(f"failed to ingest diagnosis to db: {e}")

    def _ingest_diagnoses(
        self,
        diagnosis_pairs: list[tuple[Diagnosis, Department_Diagnosis_Year]],
        department_year_id: int,
    ) -> None:
        for diagnosis_model, mapping in diagnosis_pairs:
            diagnosis_model = self._ingest_diagnosis(diagnosis_model)

            existing = (
                self.db.query(Department_Diagnosis_Year)
                .filter(
                    Department_Diagnosis_Year.department_year_id == department_year_id,
                    Department_Diagnosis_Year.diagnosis_id == diagnosis_model.id,
                )
                .first()
            )
            if existing:
                print(
                    f"Department_Diagnosis_Year already exists: department_year_id={existing.department_year_id}, diagnosis_id={existing.diagnosis_id}"
                )
                continue

            mapping.department_year_id = department_year_id
            mapping.diagnosis_id = diagnosis_model.id
            self.db.add(mapping)

    def _ingest_procedure(self, procedure_model: Procedure) -> Procedure:
        try:
            existing = (
                self.db.query(Procedure)
                .filter(Procedure.ops_code == procedure_model.ops_code)
                .first()
            )
            if existing:
                print(f"Procedure already exists: procedure_id={existing.id}")
                return existing
            self.db.add(procedure_model)
            self.db.flush()
            return procedure_model
        except Exception as e:
            raise DatabaseError(f"failed to ingest procedure to db: {e}")

    def _ingest_procedures(
        self,
        procedure_pairs: list[tuple[Procedure, Department_Procedure_Year]],
        department_year_id: int,
    ) -> None:
        for procedure_model, mapping in procedure_pairs:
            procedure_model = self._ingest_procedure(procedure_model)

            existing = (
                self.db.query(Department_Procedure_Year)
                .filter(
                    Department_Procedure_Year.department_year_id == department_year_id,
                    Department_Procedure_Year.procedure_id == procedure_model.id,
                )
                .first()
            )
            if existing:
                print(
                    f"Department_Procedure_Year already exists: department_year_id={existing.department_year_id}, procedure_id={existing.procedure_id}"
                )
                continue

            mapping.department_year_id = department_year_id
            mapping.procedure_id = procedure_model.id
            self.db.add(mapping)

    def _ingest(self, hospital_entity):
        hospital_model, hospital_year_model, dept_tuples = (
            map_hospital_report_entity_to_db_models(hospital_entity)
        )

        hospital_model = self._ingest_hospital(hospital_model)
        self._ingest_hospital_year(hospital_year_model, hospital_id=hospital_model.id)

        for (
            department_model,
            department_year_model,
            diagnosis_pairs,
            procedure_pairs,
        ) in dept_tuples:
            department_model = self._ingest_department(
                department_model, hospital_id=hospital_model.id
            )
            department_year_model = self._ingest_department_year(
                department_year_model, department_id=department_model.id
            )
            self._ingest_diagnoses(
                diagnosis_pairs, department_year_id=department_year_model.id
            )
            self._ingest_procedures(
                procedure_pairs, department_year_id=department_year_model.id
            )

        self.db.commit()
        return dept_tuples

    def _already_ingested(self, file_hash: str) -> bool:
        """
        queries trough log tables and checks if file_hash already exists
        and if status of corresponding ingestion is success
        """
        try:
            return (
                self.db.query(IngestionLog)
                .filter(
                    IngestionLog.file_hash == file_hash,
                    IngestionLog.status == IngestionStatus.SUCCESS,
                )
                .first()
                is not None
            )
        except Exception as e:
            raise DatabaseError(
                f"failed to check if file_hash already exists in db: {e}"
            )

    # Log helper Methods
    def _log(
        self,
        file_hash: str,
        status: IngestionStatus,
        started_at: datetime,
        finished_at: datetime,
        dept_tuples=None,
        ik: str = "",
        year: int = 0,
    ) -> int:
        try:
            log = IngestionLog(
                file_name=self.file_name,
                file_hash=file_hash,
                ik_number=ik,
                year=year,
                status=status,
                started_at=started_at,
                finished_at=finished_at,
                duration_seconds=(finished_at - started_at).total_seconds(),
                departments_count=len(dept_tuples) if dept_tuples else 0,
                diagnoses_count=(
                    sum(len(d) for _, _, d, _ in dept_tuples) if dept_tuples else 0
                ),
                procedures_count=(
                    sum(len(p) for _, _, _, p in dept_tuples) if dept_tuples else 0
                ),
            )
            self.db.add(log)
            self.db.commit()
            return log.id
        except Exception as e:
            raise DatabaseError(f"failed to save Ingestion log: {e}")

    def _log_error(self, ingestion_log_id: int, error_message: str) -> None:
        try:
            error = IngestionError(
                ingestion_log_id=ingestion_log_id,
                error_message=error_message,
            )
            self.db.add(error)
            self.db.commit()
        except Exception as e:
            raise DatabaseError(f"failed to save log error to db: {e}")

    def start(self, max_retries: int = 3):
        started_at = datetime.now(timezone.utc)
        file_hash = generate_file_hash(self.file)

        try:
            hospital_report_year = self._extract_year(self.file_name)
            validated_hospital_dto = self._validate(self.hospital_report_dto)
            hospital_report_entity = map_hospital_report_dto_to_entity(
                validated_hospital_dto, hospital_report_year
            )
        except Exception as e:
            finished_at = datetime.now(timezone.utc)
            log_id = self._log(
                file_hash,
                IngestionStatus.ERROR,
                started_at,
                finished_at,
                year=hospital_report_year,
            )
            self._log_error(log_id, str(e))
            return

        if self._already_ingested(file_hash):
            print(f"Skipping: {self.file_name}")
            self._log(
                file_hash,
                IngestionStatus.SKIPPED,
                started_at,
                datetime.now(timezone.utc),
                ik=hospital_report_entity.ik,
                year=hospital_report_year,
            )
            return

        last_error = None

        for attempt in range(1, max_retries + 1):
            try:
                dept_tuples = self._ingest(hospital_report_entity)
                finished_at = datetime.now(timezone.utc)
                self._log(
                    file_hash,
                    IngestionStatus.SUCCESS,
                    started_at,
                    finished_at,
                    dept_tuples=dept_tuples,
                    ik=hospital_report_entity.ik,
                    year=hospital_report_entity.year,
                )
                return
            except Exception as e:
                self.db.rollback()
                last_error = e
                print(f"Attempt {attempt}/{max_retries} failed: {e}")

        finished_at = datetime.now(timezone.utc)
        log_id = self._log(file_hash, IngestionStatus.ERROR, started_at, finished_at)
        self._log_error(log_id, str(last_error))


def main() -> None:
    db = get_sync_db()
    try:
        hospital_report_injection = HostpitalReportIngestion(FILE_PATH, db)
        hospital_report_injection.start()
    finally:
        db.close()


if __name__ == "__main__":
    main()
