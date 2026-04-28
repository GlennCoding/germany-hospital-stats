from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from shared.database import get_db
from backend.modules.diagnosis.repository import DiagnosisRepository
from backend.modules.diagnosis.service import DiagnosisService


def get_diagnosis_repository(db: AsyncSession = Depends(get_db)) -> DiagnosisRepository:
    return DiagnosisRepository(db)


def get_diagnosis_service(
    repo: DiagnosisRepository = Depends(get_diagnosis_repository),
) -> DiagnosisService:
    return DiagnosisService(repo=repo)