from fastapi import APIRouter, Depends, Query
from typing import Annotated

from backend.modules.diagnosis.dependencies import get_diagnosis_service
from backend.modules.diagnosis.service import DiagnosisService
from backend.modules.diagnosis.types.dto import DiagnosisDTO, DiagnosisSearchResultDTO

router = APIRouter()

DiagnosisServiceDep = Annotated[DiagnosisService, Depends(get_diagnosis_service)]


@router.get("/search", response_model=list[DiagnosisSearchResultDTO], status_code=200)
async def search_diagnoses(
    service: DiagnosisServiceDep,
    q: str = Query(min_length=2),
    limit: int = Query(default=20, le=100),
):
    """Search diagnoses by ICD code or term — for autocomplete."""
    return await service.search(query=q, limit=limit)


@router.get("/{icd_code}", response_model=DiagnosisDTO, status_code=200)
async def get_diagnosis(icd_code: str, service: DiagnosisServiceDep):
    """Get a single diagnosis with all its terms."""
    return await service.get_by_icd_code(icd_code)