from fastapi import APIRouter, Depends, Query
from typing import Annotated, Optional

from backend.modules.statistics.dependencies import get_statistics_service
from backend.modules.statistics.service import StatisticsService
from backend.modules.statistics.types.dto import StatsScopeDTO, BundeslandStatsDTO

router = APIRouter()

StatisticsServiceDep = Annotated[StatisticsService, Depends(get_statistics_service)]


@router.get("/", response_model=StatsScopeDTO, status_code=200)
async def get_statistics(
    service: StatisticsServiceDep,
    year: int = Query(...),
    bundesland: Optional[str] = None,
    town: Optional[str] = None,
    lat: Optional[float] = Query(default=None, ge=-90, le=90),
    lon: Optional[float] = Query(default=None, ge=-180, le=180),
    radius_km: Optional[float] = Query(default=None, gt=0, le=500),
    hospital_id: Optional[int] = None,
    icd_codes: Optional[list[str]] = Query(default=None),
    ops_codes: Optional[list[str]] = Query(default=None),
):
    """
    Aggregate statistics for a given year and scope.
    Scope auto-detected: hospital > radius > bundesland > town > national.
    Optional: compare defined icd and ops across the scopes
    """
    return await service.get_stats(
        year=year,
        bundesland=bundesland,
        town=town,
        lat=lat,
        lon=lon,
        radius_km=radius_km,
        hospital_id=hospital_id,
        icd_codes=icd_codes,
        ops_codes=ops_codes,
    )


@router.get("/bundeslaender", response_model=list[BundeslandStatsDTO], status_code=200)
async def get_bundeslaender_stats(
    service: StatisticsServiceDep,
    year: int = Query(...),
    icd_codes: Optional[list[str]] = Query(default=None),
    ops_codes: Optional[list[str]] = Query(default=None),
    limit: int = 3,
):
    """
    Aggregate stats for all bundeslaender.
    Optional: filter by icd_codes or ops_codes.
    """
    return await service.get_bundeslaender_stats(
        year=year,
        icd_codes=icd_codes,
        ops_codes=ops_codes,
        limit=limit
    )