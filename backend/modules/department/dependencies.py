from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from shared.database import get_db
from backend.modules.department.repository import DepartmentRepository
from backend.modules.department.service import DepartmentService


def get_department_repository(db: AsyncSession = Depends(get_db)) -> DepartmentRepository:
    return DepartmentRepository(db)


def get_department_service(
    repo: DepartmentRepository = Depends(get_department_repository),
) -> DepartmentService:
    return DepartmentService(repo=repo)