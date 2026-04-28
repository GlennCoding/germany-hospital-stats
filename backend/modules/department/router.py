from fastapi import APIRouter, Depends, Query
from typing import Annotated

from backend.modules.department.dependencies import get_department_service
from backend.modules.department.service import DepartmentService
from backend.modules.department.types.dto import DepartmentYearDTO, DepartmentTrendPointDTO

router = APIRouter()

DepartmentServiceDep = Annotated[DepartmentService, Depends(get_department_service)]


@router.get(
    "/{hospital_id}/years/{year}/departments",
    response_model=list[DepartmentYearDTO],
    status_code=200,
)
async def get_departments(
    hospital_id: int,
    year: int,
    service: DepartmentServiceDep,
    limit: int = Query(default=3, le=10), # limit for diagnoses and procedures
):
    """All departments for a hospital in a given year with top diagnoses and procedures."""
    return await service.get_departments_for_hospital_year(
        hospital_id=hospital_id, year=year, limit=limit
    )


@router.get(
    "/departments/{department_id}/trend",
    response_model=list[DepartmentTrendPointDTO],
    status_code=200,
)
async def get_department_trend(
    department_id: int,
    service: DepartmentServiceDep,
):
    """Year-by-year trend for a single department."""
    return await service.get_department_trend(department_id)