from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from shared.database import get_db
from backend.modules.procedure.repository import ProcedureRepository
from backend.modules.procedure.service import ProcedureService


def get_procedure_repository(db: AsyncSession = Depends(get_db)) -> ProcedureRepository:
    return ProcedureRepository(db)


def get_procedure_service(
    repo: ProcedureRepository = Depends(get_procedure_repository),
) -> ProcedureService:
    return ProcedureService(repo=repo)