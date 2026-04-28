from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from shared.database import get_db
from backend.modules.statistics.repository import StatisticsRepository
from backend.modules.statistics.service import StatisticsService


def get_statistics_repository(db: AsyncSession = Depends(get_db)) -> StatisticsRepository:
    return StatisticsRepository(db)


def get_statistics_service(
    repo: StatisticsRepository = Depends(get_statistics_repository),
) -> StatisticsService:
    return StatisticsService(repo=repo)