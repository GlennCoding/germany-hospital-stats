from fastapi import APIRouter, Depends, Query
from typing import Annotated, Optional

from backend.modules.hospital.dependencies import get_hospital_service
from backend.modules.hospital.service import HospitalService
from backend.modules.hospital.types.dto import (
    HospitalDetailDTO,
    HospitalMapDTO,
    HospitalYearDTO,
    NearestHospitalDTO,
    RadiusResultDTO,
    TrendPointDTO,
)

router = APIRouter()

HospitalServiceDep = Annotated[HospitalService, Depends(get_hospital_service)]


# ------------------------------------------------------------------
# Static routes — must come BEFORE /{hospital_id}
# ------------------------------------------------------------------

@router.get("/", response_model=list[HospitalMapDTO], status_code=200)
async def get_map_hospitals(
    service: HospitalServiceDep,
    year: int = Query(...),
    town: Optional[str] = None,
    state: Optional[str] = None,
    postal_code: Optional[str] = None,
):
    """All hospitals for a given year — optimized for map rendering."""
    return await service.get_map_hospitals(
        year=year, town=town, state=state, postal_code=postal_code
    )


@router.get("/search", response_model=list[HospitalMapDTO], status_code=200)
async def search_hospitals(
    service: HospitalServiceDep,
    q: str = Query(min_length=2),
    year: Optional[int] = None,
    limit: int = Query(default=20, le=100),
):
    """Search hospitals by name, town or postal code."""
    return await service.search(query=q, year=year, limit=limit)


@router.get("/years", response_model=list[int], status_code=200)
async def get_available_years(service: HospitalServiceDep):
    """All years available in the dataset."""
    return await service.get_available_years()


@router.get("/geo/nearest", response_model=list[NearestHospitalDTO], status_code=200)
async def get_nearest(
    service: HospitalServiceDep,
    lat: float = Query(..., ge=-90, le=90),
    lon: float = Query(..., ge=-180, le=180),
    year: Optional[int] = None,
    limit: int = Query(default=10, le=50),
):
    """Nearest hospitals to a coordinate."""
    return await service.get_nearest(lat=lat, lon=lon, year=year, limit=limit)


@router.get("/geo/radius", response_model=RadiusResultDTO, status_code=200)
async def get_in_radius(
    service: HospitalServiceDep,
    lat: float = Query(..., ge=-90, le=90),
    lon: float = Query(..., ge=-180, le=180),
    radius_km: float = Query(..., gt=0, le=500),
    year: Optional[int] = None,
    limit: int = Query(default=200, le=500),
    offset: int = 0,
):
    """All hospitals within a radius of a coordinate."""
    return await service.get_in_radius(
        lat=lat, lon=lon, radius_km=radius_km, year=year, limit=limit, offset=offset
    )


# ------------------------------------------------------------------
# Dynamic routes — /{hospital_id} and nested
# ------------------------------------------------------------------

@router.get("/{hospital_id}", response_model=HospitalDetailDTO, status_code=200)
async def get_hospital(hospital_id: int, service: HospitalServiceDep):
    """Single hospital by internal ID."""
    return await service.get_hospital(hospital_id)


@router.get("/{hospital_id}/years", response_model=list[HospitalYearDTO], status_code=200)
async def get_hospital_years(hospital_id: int, service: HospitalServiceDep):
    """All yearly snapshots for one hospital."""
    return await service.get_hospital_years(hospital_id)


@router.get("/{hospital_id}/years/latest", response_model=HospitalYearDTO, status_code=200)
async def get_latest_year(hospital_id: int, service: HospitalServiceDep):
    """Most recent snapshot for one hospital."""
    return await service.get_latest_year(hospital_id)


@router.get("/{hospital_id}/years/{year}", response_model=HospitalYearDTO, status_code=200)
async def get_hospital_year(hospital_id: int, year: int, service: HospitalServiceDep):
    """Specific year snapshot for one hospital."""
    return await service.get_hospital_year(hospital_id, year)


@router.get("/{hospital_id}/trend", response_model=list[TrendPointDTO], status_code=200)
async def get_trend(hospital_id: int, service: HospitalServiceDep):
    """Year-by-year trend for one hospital."""
    return await service.get_trend(hospital_id)