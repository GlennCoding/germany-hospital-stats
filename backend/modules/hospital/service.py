from typing import Optional

from backend.modules.hospital.repository import HospitalRepository
from backend.modules.hospital.exceptions import (
    HospitalNotFound,
    HospitalYearNotFound,
    InvalidCoordinates,
    InvalidRadius,
)
from shared.models.hospital_year_model import Hospital_Year 
from shared.models.hospital_model import Hospital
from backend.modules.hospital.types.entity import HospitalEntity, HospitalYearEntity
from backend.modules.hospital.types.dto import (
    HospitalDetailDTO,
    HospitalMapDTO,
    HospitalYearDTO,
    NearestHospitalDTO,
    RadiusResultDTO,
    TopCodeDTO,
    TrendPointDTO,
)

from backend.modules.hospital.mappers.to_map_dto import to_map_dto
from backend.modules.hospital.mappers.to_year_dto import to_year_dto


class HospitalService:

    def __init__(self, repo: HospitalRepository):
        self.repo = repo

    # ------------------------------------------------------------------
    # Hospital
    # ------------------------------------------------------------------

    async def get_hospital(self, hospital_id: int, year: Optional[int] = None) -> HospitalDetailDTO:
        hospital = await self.repo.get_by_id(hospital_id)
        if not hospital:
            raise HospitalNotFound(hospital_id)
        top_icd_rows = await self.repo.get_top_icd(hospital_id, year=year)
        top_ops_rows = await self.repo.get_top_ops(hospital_id, year=year)
        return HospitalDetailDTO(
            id=hospital.id,
            ik_number=hospital.ik_number,
            top_icd=[
                TopCodeDTO(code=r.icd_code, term=r.term, total_cases=r.total_cases)
                for r in top_icd_rows
            ],
            top_ops=[
                TopCodeDTO(code=r.ops_code, term=r.term, total_cases=r.total_cases)
                for r in top_ops_rows
            ],
        )

    # ------------------------------------------------------------------
    # Hospital_Year
    # ------------------------------------------------------------------

    async def get_hospital_year(self, hospital_id: int, year: int) -> HospitalYearDTO:
        hospital = await self._assert_exists(hospital_id)
        hy = await self.repo.get_year(hospital_id, year)
        if not hy:
            raise HospitalYearNotFound(hospital_id, year)
        return to_year_dto(hy, hospital.ik_number)

    async def get_hospital_years(self, hospital_id: int) -> list[HospitalYearDTO]:
        hospital = await self._assert_exists(hospital_id)
        rows = await self.repo.get_years(hospital_id)
        return [to_year_dto(r, hospital.ik_number) for r in rows]

    async def get_latest_year(self, hospital_id: int) -> HospitalYearDTO:
        hospital = await self._assert_exists(hospital_id)
        hy = await self.repo.get_latest_year(hospital_id)
        if not hy:
            raise HospitalYearNotFound(hospital_id, 0)
        return to_year_dto(hy, hospital.ik_number)

    async def get_available_years(self) -> list[int]:
        return await self.repo.get_available_years()

    # ------------------------------------------------------------------
    # Map list
    # ------------------------------------------------------------------

    async def get_map_hospitals(
        self,
        year: int,
        town: Optional[str],
        state: Optional[str],
        postal_code: Optional[str],
    ) -> list[HospitalMapDTO]:
        rows = await self.repo.get_map_hospitals(
            year=year, town=town, state=state, postal_code=postal_code
        )
        return [to_map_dto(hy, ik) for hy, ik in rows]

    async def search(
        self,
        query: str,
        year: Optional[int],
        limit: int,
    ) -> list[HospitalMapDTO]:
        pattern = f"%{query.strip()}%" # remove whitespace
        rows = await self.repo.search(pattern=pattern, year=year, limit=limit)
        return [to_map_dto(hy, ik) for hy, ik in rows]

    # ------------------------------------------------------------------
    # Geo
    # ------------------------------------------------------------------

    async def get_nearest(
        self,
        lat: float,
        lon: float,
        year: Optional[int],
        limit: int,
    ) -> list[NearestHospitalDTO]:
        self._validate_coords(lat, lon)
        rows = await self.repo.get_nearest(lat=lat, lon=lon, year=year, limit=limit)
        return [
            NearestHospitalDTO(
                hospital_year_id=hy.id,
                hospital_id=hy.hospital_id,
                ik_number=ik,
                name=hy.name,
                year=hy.year,
                latitude=hy.latitude,
                longitude=hy.longitude,
                town=hy.town,
                state=hy.state,
                distance_m=round(dist, 1),
            )
            for hy, ik, dist in rows
        ]

    async def get_in_radius(
        self,
        lat: float,
        lon: float,
        radius_km: float,
        year: Optional[int],
    ) -> RadiusResultDTO:
        self._validate_coords(lat, lon)

        radius_m = radius_km * 1000
        rows, number_of_rows = await self.repo.get_in_radius(
            lat=lat, lon=lon, radius_m=radius_m, year=year
        )

        return RadiusResultDTO(
            total=number_of_rows,
            lat=lat,
            lon=lon,
            radius_km=radius_km,
            results=[
                NearestHospitalDTO(
                    hospital_year_id=hy.id,
                    hospital_id=hy.hospital_id,
                    ik_number=ik,
                    name=hy.name,
                    year=hy.year,
                    latitude=hy.latitude,
                    longitude=hy.longitude,
                    town=hy.town,
                    state=hy.state,
                    distance_m=round(dist, 1),
                )
                for hy, ik, dist in rows
            ],
        )

    # ------------------------------------------------------------------
    # Trend
    # ------------------------------------------------------------------

    async def get_trend(self, hospital_id: int) -> list[TrendPointDTO]:
        await self._assert_exists(hospital_id)
        rows = await self.repo.get_trend(hospital_id)
        return [TrendPointDTO(**r._mapping) for r in rows]

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    async def _assert_exists(self, hospital_id: int) -> Hospital:
        hospital = await self.repo.get_by_id(hospital_id)
        if not hospital:
            raise HospitalNotFound(hospital_id)
        return hospital  

    @staticmethod
    def _validate_coords(lat: float, lon: float) -> None:
        if not (-90 <= lat <= 90) or not (-180 <= lon <= 180):
            raise InvalidCoordinates()
