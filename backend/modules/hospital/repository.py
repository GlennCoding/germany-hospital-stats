from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import and_, func, select
from geoalchemy2.functions import ST_DWithin, ST_Distance, ST_MakePoint, ST_SetSRID
from typing import Optional

from shared.models.hospital_model import Hospital
from shared.models.hospital_year_model import Hospital_Year
from shared.models.department_model import Department
from shared.models.department_year_model import Department_Year
from shared.models.department_diagnosis_year_model import Department_Diagnosis_Year
from shared.models.department_procedure_year_model import Department_Procedure_Year
from shared.models.diagnosis_model import Diagnosis
from shared.models.diagnosis_term_model import DiagnosisTerm
from shared.models.procedure_model import Procedure
from shared.models.procedure_term_model import ProcedureTerm


def _point(lat: float, lon: float):
    return ST_SetSRID(ST_MakePoint(lon, lat), 4326).cast(Hospital_Year.location.type)


"""helper method for getting the most recent year of a given hospital"""
def _latest_subq():
    return (
        select(
            Hospital_Year.hospital_id,
            func.max(Hospital_Year.year).label("max_year"),
        )
        .group_by(Hospital_Year.hospital_id)
        .subquery()
    )


class HospitalRepository:

    def __init__(self, db: AsyncSession):
        self.db = db

    # ------------------------------------------------------------------
    # Hospital
    # ------------------------------------------------------------------

    async def get_by_id(self, hospital_id: int) -> Hospital | None:
        result = await self.db.execute(
            select(Hospital).where(Hospital.id == hospital_id)
        )
        return result.scalar_one_or_none()

    async def get_by_ik(self, ik_number: int) -> Hospital | None:
        result = await self.db.execute(
            select(Hospital).where(Hospital.ik_number == ik_number)
        )
        return result.scalar_one_or_none()

    # ------------------------------------------------------------------
    # Hospital_Year — lookups
    # ------------------------------------------------------------------

    async def get_year(self, hospital_id: int, year: int) -> Hospital_Year | None:
        result = await self.db.execute(
            select(Hospital_Year)
            .where(Hospital_Year.hospital_id == hospital_id)
            .where(Hospital_Year.year == year)
        )
        return result.scalar_one_or_none()

    async def get_years(self, hospital_id: int) -> list[Hospital_Year]:
        result = await self.db.execute(
            select(Hospital_Year)
            .where(Hospital_Year.hospital_id == hospital_id)
            .order_by(Hospital_Year.year.desc())
        )
        return result.scalars().all()

    async def get_latest_year(self, hospital_id: int) -> Hospital_Year | None:
        result = await self.db.execute(
            select(Hospital_Year)
            .where(Hospital_Year.hospital_id == hospital_id)
            .order_by(Hospital_Year.year.desc())
            .limit(1)
        )
        return result.scalar_one_or_none()

    async def get_available_years(self) -> list[int]:
        result = await self.db.execute(
            select(Hospital_Year.year)
            .distinct()
            .order_by(Hospital_Year.year.desc())
        )
        return list(result.scalars().all())

    # ------------------------------------------------------------------
    # Hospital_Year — map list
    # ------------------------------------------------------------------

    async def get_map_hospitals(
        self,
        year: int,
        town: Optional[str] = None,
        state: Optional[str] = None,
        postal_code: Optional[str] = None,
    ) -> list[tuple[Hospital_Year, int]]:
        """Returns (Hospital_Year, ik_number) tuples for map rendering."""
        q = (
            select(Hospital_Year, Hospital.ik_number)  # return Hospital_year and  ik_number
            .join(Hospital, Hospital.id == Hospital_Year.hospital_id) # join Hospital based on hospital_id
            .where(Hospital_Year.year == year) 
            .where(Hospital_Year.location.isnot(None))
            .order_by(Hospital_Year.name)
        )
        # requirements
        if town:
            q = q.where(func.lower(Hospital_Year.town) == town.lower())
        if state:
            q = q.where(func.lower(Hospital_Year.state) == state.lower())
        if postal_code:
            q = q.where(Hospital_Year.postal_code == postal_code)

        rows = (await self.db.execute(q)).all()
        return [(r.Hospital_Year, r.ik_number) for r in rows]

    async def search(
        self,
        pattern: str,
        year: Optional[int],
        limit: int,
    ) -> list[tuple[Hospital_Year, int]]:
        q = (
            select(Hospital_Year, Hospital.ik_number)
            .join(Hospital, Hospital.id == Hospital_Year.hospital_id)
            .where(
                # check all possible matches
                Hospital_Year.name.ilike(pattern)
                | Hospital_Year.town.ilike(pattern)
                | Hospital_Year.postal_code.ilike(pattern)
            )
            .order_by(Hospital_Year.year.desc(), Hospital_Year.name)
            .limit(limit)
        )
        if year:
            q = q.where(Hospital_Year.year == year)
        else:
            """fallback: get latest year"""
            subq = _latest_subq()
            q = q.join(
                subq,
                (Hospital_Year.hospital_id == subq.c.hospital_id)
                & (Hospital_Year.year == subq.c.max_year),
            )
        rows = (await self.db.execute(q)).all()
        return [(r.Hospital_Year, r.ik_number) for r in rows]

    # ------------------------------------------------------------------
    # Geo
    # ------------------------------------------------------------------

# unused
    async def get_nearest(
        self,
        lat: float,
        lon: float,
        year: Optional[int],
        limit: int,
    ) -> list[tuple[Hospital_Year, int, float]]:
        """Returns (Hospital_Year, ik_number, distance_m)."""
        point = _point(lat, lon) # get postgis point for lat and lon
        q = (
            select(
                Hospital_Year,
                Hospital.ik_number,
                ST_Distance(Hospital_Year.location, point).label("distance_m"), # meter distance between given location and hospital
            )
            .join(Hospital, Hospital.id == Hospital_Year.hospital_id)
            .where(Hospital_Year.location.isnot(None))
            .order_by("distance_m") # closest hospital first
            .limit(limit)
        )
        if year:
            q = q.where(Hospital_Year.year == year)
        else:
            """if no year is given, take most recent"""
            subq = _latest_subq()
            q = q.join(
                subq,
                (Hospital_Year.hospital_id == subq.c.hospital_id)
                & (Hospital_Year.year == subq.c.max_year),
            )
        rows = (await self.db.execute(q)).all()
        return [(r.Hospital_Year, r.ik_number, r.distance_m) for r in rows]

# unused
    async def get_in_radius(
        self,
        lat: float,
        lon: float,
        radius_m: float,
        year: Optional[int],
    ) -> tuple[list[tuple[Hospital_Year, int, float]], int]:
        point = _point(lat, lon)
        q = (
            select(
                Hospital_Year,
                Hospital.ik_number,
                ST_Distance(Hospital_Year.location, point).label("distance_m"), # distance in meters, not used in frontend currently
            )
            .join(Hospital, Hospital.id == Hospital_Year.hospital_id)
            .where(Hospital_Year.location.isnot(None))
            .where(ST_DWithin(Hospital_Year.location, point, radius_m))
            .order_by("distance_m")
        )
        if year:
            q = q.where(Hospital_Year.year == year)
        else:
            subq = _latest_subq()
            q = q.join(
                subq,
                (Hospital_Year.hospital_id == subq.c.hospital_id)
                & (Hospital_Year.year == subq.c.max_year),
            )
        rows = (await self.db.execute(q)).all()
        number_of_rows = len(rows)
        return [(r.Hospital_Year, r.ik_number, r.distance_m) for r in rows], number_of_rows

    # ------------------------------------------------------------------
    # Top ICD / OPS
    # ------------------------------------------------------------------

    async def get_top_icd(self, hospital_id: int, year: Optional[int] = None, limit: int = 3):
        latest_year = (
            select(func.max(Hospital_Year.year))
            .where(Hospital_Year.hospital_id == hospital_id)
            .scalar_subquery()
        )
        effective_year = year if year is not None else latest_year
        term_subq = (
            select(DiagnosisTerm.icd_id, func.min(DiagnosisTerm.term).label("term"))
            .group_by(DiagnosisTerm.icd_id)
            .subquery()
        )
        q = (
            select(
                Diagnosis.icd_code,
                term_subq.c.term,
                func.sum(Department_Diagnosis_Year.case_amount).label("total_cases"),
            )
            .select_from(Department)
            .join(
                Hospital_Year,
                and_(
                    Hospital_Year.hospital_id == Department.hospital_id,
                    Hospital_Year.year == effective_year,
                ),
            )
            .join(
                Department_Year,
                and_(
                    Department_Year.department_id == Department.id,
                    Department_Year.year == effective_year,
                ),
            )
            .join(
                Department_Diagnosis_Year,
                Department_Diagnosis_Year.department_year_id == Department_Year.id,
            )
            .join(Diagnosis, Diagnosis.id == Department_Diagnosis_Year.diagnosis_id)
            .outerjoin(term_subq, term_subq.c.icd_id == Diagnosis.id)
            .where(Department.hospital_id == hospital_id)
            .where(Department_Diagnosis_Year.case_amount.isnot(None))
            .group_by(Diagnosis.icd_code, term_subq.c.term)
            .order_by(func.sum(Department_Diagnosis_Year.case_amount).desc())
            .limit(limit)
        )
        result = await self.db.execute(q)
        return result.all()

    async def get_top_ops(self, hospital_id: int, year: Optional[int] = None, limit: int = 3):
        latest_year = (
            select(func.max(Hospital_Year.year))
            .where(Hospital_Year.hospital_id == hospital_id)
            .scalar_subquery()
        )
        effective_year = year if year is not None else latest_year
        term_subq = (
            select(ProcedureTerm.procedure_id, func.min(ProcedureTerm.term).label("term"))
            .group_by(ProcedureTerm.procedure_id)
            .subquery()
        )
        q = (
            select(
                Procedure.ops_code,
                term_subq.c.term,
                func.sum(Department_Procedure_Year.case_amount).label("total_cases"),
            )
            .select_from(Department)
            .join(
                Hospital_Year,
                and_(
                    Hospital_Year.hospital_id == Department.hospital_id,
                    Hospital_Year.year == effective_year,
                ),
            )
            .join(
                Department_Year,
                and_(
                    Department_Year.department_id == Department.id,
                    Department_Year.year == effective_year,
                ),
            )
            .join(
                Department_Procedure_Year,
                Department_Procedure_Year.department_year_id == Department_Year.id,
            )
            .join(Procedure, Procedure.id == Department_Procedure_Year.procedure_id)
            .outerjoin(term_subq, term_subq.c.procedure_id == Procedure.id)
            .where(Department.hospital_id == hospital_id)
            .where(Department_Procedure_Year.case_amount.isnot(None))
            .group_by(Procedure.ops_code, term_subq.c.term)
            .order_by(func.sum(Department_Procedure_Year.case_amount).desc())
            .limit(limit)
        )
        result = await self.db.execute(q)
        return result.all()

    # ------------------------------------------------------------------
    # Trend
    # ------------------------------------------------------------------

    async def get_trend(self, hospital_id: int):
        result = await self.db.execute(
            select(
                Hospital_Year.year,
                Hospital_Year.bed_count,
                Hospital_Year.inpatient_cases,
                Hospital_Year.partial_inpatient_cases,
                Hospital_Year.outpatient_cases,
            )
            .where(Hospital_Year.hospital_id == hospital_id)
            .order_by(Hospital_Year.year)
        )
        return result.all()