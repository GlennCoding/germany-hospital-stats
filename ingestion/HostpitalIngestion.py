import json
import os

from sqlalchemy.orm import Session

from ingestion.types.entities import HospitalEntity
from ingestion.types.source_models import Qualitaetsbericht
from ingestion.utils.mappers import (
    map_hospital_entity_to_db_models,
    map_hospital_source_model_to_entity,
)
from shared.database import get_sync_db

FILE_PATH = "./ingest/261320010-772895000-2022-xml.json"


class HostpitalIngestion:
    def __init__(self, file_path, db: Session):
        self.file = file_path
        self.file_name = os.path.basename(file_path)
        self._load()
        self.db = db

    def _load(self):
        try:
            with open(self.file) as f:
                self.hospital_source_data = json.load(f)
        except Exception as e:
            raise RuntimeError(f"Can't load JSON: {e}")

    def _validate(self, hospital_source_data):
        return Qualitaetsbericht.model_validate(hospital_source_data)

    def _map_source_model_to_entity(
        self, validated_hospital: dict, year: int
    ) -> HospitalEntity:
        return map_hospital_source_model_to_entity(validated_hospital, year)

    def _extract_year(self, file_name: str) -> int:
        return int(file_name.split("-")[2])

    def _transform(self, validated_hospital, file_name) -> HospitalEntity:
        year = self._extract_year(file_name)
        hospital_entity = self._map_source_model_to_entity(validated_hospital, year)
        return hospital_entity

    def _ingest(self, hospital_entity):
        self.db
        hospital_model, hospital_year_model = map_hospital_entity_to_db_models(
            hospital_entity
        )
        self.db.add(hospital_model)
        self.db.add(hospital_year_model)
        self.db.commit()

    def start(self):
        try:
            validated_hospital = self._validate(self.hospital_source_data)
            hospital_entity = self._transform(validated_hospital, self.file_name)
            self._ingest(hospital_entity)
        except Exception as e:
            print("Hospital ingestion failed", e)


hospital_injection = HostpitalIngestion(FILE_PATH, get_sync_db())
