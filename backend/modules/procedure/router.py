from fastapi import APIRouter, Depends, Query
from typing import Annotated

from backend.modules.procedure.dependencies import get_procedure_service
from backend.modules.procedure.service import ProcedureService
from backend.modules.procedure.types.dto import ProcedureDTO, ProcedureSearchResultDTO

router = APIRouter()

ProcedureServiceDep = Annotated[ProcedureService, Depends(get_procedure_service)]


@router.get("/search", response_model=list[ProcedureSearchResultDTO], status_code=200)
async def search_procedures(
    service: ProcedureServiceDep,
    q: str = Query(min_length=2),
    limit: int = Query(default=20, le=100),
):
    """Search procedures by OPS code or term — for autocomplete."""
    return await service.search(query=q, limit=limit)


@router.get("/{ops_code}", response_model=ProcedureDTO, status_code=200)
async def get_procedure(ops_code: str, service: ProcedureServiceDep):
    """Get a single procedure with all its terms."""
    return await service.get_by_ops_code(ops_code)