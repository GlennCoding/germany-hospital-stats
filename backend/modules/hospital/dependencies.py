from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from shared.database import get_db
from backend.modules.hospital.repository import HospitalRepository
from backend.modules.hospital.service import HospitalService


def get_hospital_repository(db: AsyncSession = Depends(get_db)) -> HospitalRepository:
    return HospitalRepository(db)


def get_hospital_service(
    repo: HospitalRepository = Depends(get_hospital_repository),
) -> HospitalService:
    return HospitalService(repo=repo)