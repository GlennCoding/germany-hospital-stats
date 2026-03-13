import json
from pathlib import Path

from sqlalchemy.orm import Session


from ingestion.types.source_models import HospitalReportDTO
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

    def _ingest(self, hospital_entity):
        hospital_model, hospital_year_model = map_hospital_report_entity_to_db_models(
            hospital_entity
        )
        self.db.add(hospital_model)
        self.db.flush()  # assign hospital_model.id before using it
        hospital_year_model.hospital_id = hospital_model.id
        self.db.add(hospital_year_model)
        self.db.commit()

    def start(self):
        try:
            validated_hospital_dto = self._validate(self.hospital_report_dto)
            hopsital_report_year = self._extract_year(self.file_name)
            hospital_report_entity = map_hospital_report_dto_to_entity(
                validated_hospital_dto, hopsital_report_year
            )
            self._ingest(hospital_report_entity)
        except Exception as e:
            print("Hospital ingestion failed", e)


def main() -> None:
    db = get_sync_db()
    try:
        hospital_report_injection = HostpitalReportIngestion(FILE_PATH, db)
        hospital_report_injection.start()
    finally:
        db.close()


if __name__ == "__main__":
    main()
