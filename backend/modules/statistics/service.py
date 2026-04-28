from typing import Optional
from collections import defaultdict

from backend.modules.statistics.repository import StatisticsRepository
from backend.modules.statistics.types.dto import (
    StatsScopeDTO,
    BundeslandStatsDTO,
    TopDiagnosisDTO,
    TopProcedureDTO,
)


def _determine_scope(bundesland, town, lat, lon, radius_km, hospital_id) -> str:
    if hospital_id is not None:
        return "hospital"
    if lat is not None and lon is not None and radius_km is not None:
        return "radius"
    if bundesland is not None:
        return "bundesland"
    if town is not None:
        return "town"
    return "national"


def _to_top_diagnosis(row) -> TopDiagnosisDTO:
    return TopDiagnosisDTO(
        icd_code=row.icd_code,
        term=row.term,
        total_cases=row.total_cases or 0,
    )


def _to_top_procedure(row) -> TopProcedureDTO:
    return TopProcedureDTO(
        ops_code=row.ops_code,
        term=row.term,
        total_cases=row.total_cases or 0,
    )


class StatisticsService:

    def __init__(self, repo: StatisticsRepository):
        self.repo = repo

    async def get_stats(
        self,
        year: int,
        bundesland: Optional[str] = None,
        town: Optional[str] = None,
        lat: Optional[float] = None,
        lon: Optional[float] = None,
        radius_km: Optional[float] = None,
        hospital_id: Optional[int] = None,
        icd_codes: Optional[list[str]] = None,
        ops_codes: Optional[list[str]] = None,
    ) -> StatsScopeDTO:

        scope = _determine_scope(bundesland, town, lat, lon, radius_km, hospital_id)

        scope_kwargs = dict( # prevent repetition
            year=year,
            bundesland=bundesland,
            town=town,
            lat=lat,
            lon=lon,
            radius_km=radius_km,
            hospital_id=hospital_id,
        )

        agg = await self.repo.get_hospital_aggregates(**scope_kwargs)
        diag_rows = await self.repo.get_top_diagnoses(**scope_kwargs, icd_codes=icd_codes)
        proc_rows = await self.repo.get_top_procedures(**scope_kwargs, ops_codes=ops_codes)

        return StatsScopeDTO(
            year=year,
            scope=scope,
            bundesland=bundesland,
            town=town,
            hospital_id=hospital_id,
            lat=lat,
            lon=lon,
            radius_km=radius_km,
            hospital_count=agg.hospital_count or 0,
            total_beds=agg.total_beds,
            avg_beds=round(agg.avg_beds or 0, 1),
            total_inpatient_cases=agg.total_inpatient,
            avg_inpatient_cases=round(agg.avg_inpatient or 0, 1),
            total_partial_inpatient_cases=agg.total_partial_inpatient,
            total_outpatient_cases=agg.total_outpatient,
            avg_outpatient_cases=round(agg.avg_outpatient or 0, 1),
            top_diagnoses=[_to_top_diagnosis(r) for r in diag_rows],
            top_procedures=[_to_top_procedure(r) for r in proc_rows],
        )

    async def get_bundeslaender_stats(
        self,
        year: int,
        icd_codes: Optional[list[str]] = None,
        ops_codes: Optional[list[str]] = None,
        limit: int = 3,
    ) -> list[BundeslandStatsDTO]:

        agg_rows = await self.repo.get_bundeslaender_aggregates(year) # aggregated hospital stats
        diag_rows = await self.repo.get_bundeslaender_top_diagnoses(year, icd_codes=icd_codes)
        proc_rows = await self.repo.get_bundeslaender_top_procedures(year, ops_codes=ops_codes)

        diag_by_bl: dict[str, list] = defaultdict(list)
        for r in diag_rows:
            diag_by_bl[r.bundesland].append(_to_top_diagnosis(r))

        proc_by_bl: dict[str, list] = defaultdict(list)
        for r in proc_rows:
            proc_by_bl[r.bundesland].append(_to_top_procedure(r))

        result = []
        for row in agg_rows:
            bl = row.bundesland
            result.append(BundeslandStatsDTO(
                bundesland=bl,
                year=year,
                hospital_count=row.hospital_count or 0,
                total_beds=row.total_beds,
                total_inpatient_cases=row.total_inpatient,
                total_outpatient_cases=row.total_outpatient,
                top_diagnoses=diag_by_bl[bl][:limit],
                top_procedures=proc_by_bl[bl][:limit],
            ))

        return result