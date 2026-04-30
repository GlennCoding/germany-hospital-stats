from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import func, select, and_
from geoalchemy2.functions import ST_DWithin, ST_MakePoint, ST_SetSRID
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


def _scope_filter(
    q,
    year: int,
    bundesland=None,
    town=None,
    lat=None,
    lon=None,
    radius_km=None,
    hospital_id=None,
):
    q = q.where(Hospital_Year.year == year)
    if hospital_id is not None:
        q = q.where(Hospital_Year.hospital_id == hospital_id)
    if bundesland is not None:
        q = q.where(func.lower(Hospital_Year.state) == bundesland.lower())
    if town is not None:
        q = q.where(func.lower(Hospital_Year.town) == town.lower())
    if lat is not None and lon is not None and radius_km is not None:
        point = _point(lat, lon)
        q = q.where(Hospital_Year.location.isnot(None))
        q = q.where(ST_DWithin(Hospital_Year.location, point, radius_km * 1000))
    return q


def _diagnosis_term_subq():
    return (
        select(DiagnosisTerm.icd_id, func.min(DiagnosisTerm.term).label("term"))
        .group_by(DiagnosisTerm.icd_id)
        .subquery()
    )


def _procedure_term_subq():
    return (
        select(ProcedureTerm.procedure_id, func.min(ProcedureTerm.term).label("term"))
        .group_by(ProcedureTerm.procedure_id)
        .subquery()
    )


class StatisticsRepository:

    def __init__(self, db: AsyncSession):
        self.db = db

    # ------------------------------------------------------------------
    # Hospital aggregates
    # ------------------------------------------------------------------

    async def get_hospital_aggregates(
        self,
        year: int,
        bundesland: Optional[str] = None,
        town: Optional[str] = None,
        lat: Optional[float] = None,
        lon: Optional[float] = None,
        radius_km: Optional[float] = None,
        hospital_id: Optional[int] = None,
    ):
        q = select(
            # sum up all hospital data
            func.count(Hospital_Year.id).label("hospital_count"),
            func.sum(Hospital_Year.bed_count).label("total_beds"),
            func.avg(Hospital_Year.bed_count).label("avg_beds"),
            func.sum(Hospital_Year.inpatient_cases).label("total_inpatient"),
            func.avg(Hospital_Year.inpatient_cases).label("avg_inpatient"),
            func.sum(Hospital_Year.partial_inpatient_cases).label(
                "total_partial_inpatient"
            ),
            func.sum(Hospital_Year.outpatient_cases).label("total_outpatient"),
            func.avg(Hospital_Year.outpatient_cases).label("avg_outpatient"),
        )
        # filter param
        q = _scope_filter(
            q,
            year,
            bundesland=bundesland,
            town=town,
            lat=lat,
            lon=lon,
            radius_km=radius_km,
            hospital_id=hospital_id,
        )
        result = await self.db.execute(q)
        return result.one()

    # ------------------------------------------------------------------
    # Top diagnoses — scoped
    # ------------------------------------------------------------------

    async def get_top_diagnoses(
        self,
        year: int,
        limit: int = 3,
        bundesland: Optional[str] = None,
        town: Optional[str] = None,
        lat: Optional[float] = None,
        lon: Optional[float] = None,
        radius_km: Optional[float] = None,
        hospital_id: Optional[int] = None,
        icd_codes: Optional[list[str]] = None,
    ):
        term_subq = _diagnosis_term_subq()
        q = (
            select(
                Diagnosis.icd_code,
                term_subq.c.term,
                func.sum(Department_Diagnosis_Year.case_amount).label("total_cases"),
            )
            .select_from(Department)
            # Hospital_Year join
            .join(
                Hospital_Year,
                and_(
                    Hospital_Year.hospital_id == Department.hospital_id,
                    Hospital_Year.year == year,
                ),
            )
            # Department_Year for this year
            .join(
                Department_Year,
                and_(
                    Department_Year.department_id == Department.id,
                    Department_Year.year == year,
                ),
            )
            # Diagnoses for that department-year
            .join(
                Department_Diagnosis_Year,
                Department_Diagnosis_Year.department_year_id == Department_Year.id,
            )
            # Diagnosis + term
            .join(Diagnosis, Diagnosis.id == Department_Diagnosis_Year.diagnosis_id)
            .outerjoin(term_subq, term_subq.c.icd_id == Diagnosis.id)
            # Filters
            .where(Department_Diagnosis_Year.case_amount.isnot(None))
            # Aggregation
            .group_by(Diagnosis.icd_code, term_subq.c.term)
            .order_by(func.sum(Department_Diagnosis_Year.case_amount).desc())
            .limit(limit)
        )
        q = _scope_filter(
            q,
            year,
            bundesland=bundesland,
            town=town,
            lat=lat,
            lon=lon,
            radius_km=radius_km,
            hospital_id=hospital_id,
        )
        if icd_codes:
            q = q.where(Diagnosis.icd_code.in_(icd_codes))
        result = await self.db.execute(q)
        return result.all()

    # ------------------------------------------------------------------
    # Top procedures — scoped
    # ------------------------------------------------------------------

    async def get_top_procedures(
        self,
        year: int,
        limit: int = 3,
        bundesland: Optional[str] = None,
        town: Optional[str] = None,
        lat: Optional[float] = None,
        lon: Optional[float] = None,
        radius_km: Optional[float] = None,
        hospital_id: Optional[int] = None,
        ops_codes: Optional[list[str]] = None,
    ):
        term_subq = _procedure_term_subq()  # whatever your equivalent is
        q = (
            select(
                Procedure.ops_code,
                term_subq.c.term,
                func.sum(Department_Procedure_Year.case_amount).label("total_cases"),
            )
            .select_from(Department)
            # Hospital_Year join
            .join(
                Hospital_Year,
                and_(
                    Hospital_Year.hospital_id == Department.hospital_id,
                    Hospital_Year.year == year,
                ),
            )
            # Department_Year for this year
            .join(
                Department_Year,
                and_(
                    Department_Year.department_id == Department.id,
                    Department_Year.year == year,
                ),
            )
            # Procedures for that department-year
            .join(
                Department_Procedure_Year,
                Department_Procedure_Year.department_year_id == Department_Year.id,
            )
            # Procedure + term
            .join(Procedure, Procedure.id == Department_Procedure_Year.procedure_id)
            .outerjoin(term_subq, term_subq.c.procedure_id == Procedure.id)
            # Filters
            .where(Department_Procedure_Year.case_amount.isnot(None))
            # Aggregation
            .group_by(Procedure.ops_code, term_subq.c.term)
            .order_by(func.sum(Department_Procedure_Year.case_amount).desc())
            .limit(limit)
        )
        q = _scope_filter(
            q,
            year,
            bundesland=bundesland,
            town=town,
            lat=lat,
            lon=lon,
            radius_km=radius_km,
            hospital_id=hospital_id,
        )
        if ops_codes:
            q = q.where(Procedure.ops_code.in_(ops_codes))
        result = await self.db.execute(q)
        return result.all()

    # ------------------------------------------------------------------
    # Bundeslaender overview
    # ------------------------------------------------------------------

    async def get_bundeslaender_aggregates(self, year: int):
        """aggregated hospital stats"""
        result = await self.db.execute(
            select(
                Hospital_Year.state.label("bundesland"),
                func.count(Hospital_Year.id).label(
                    "hospital_count"
                ),  # number of hospitals
                func.sum(Hospital_Year.bed_count).label("total_beds"),  # number of beds
                func.sum(Hospital_Year.inpatient_cases).label(
                    "total_inpatient"
                ),  # number of patients
                func.sum(Hospital_Year.outpatient_cases).label("total_outpatient"),
            )
            .where(Hospital_Year.year == year)
            .where(Hospital_Year.state.isnot(None))
            .group_by(Hospital_Year.state)
            .order_by(Hospital_Year.state)
        )
        return result.all()

    async def get_bundeslaender_top_diagnoses(
        self,
        year: int,
        icd_codes: Optional[list[str]] = None,
    ):
        term_subq = _diagnosis_term_subq()  # get first term
        q = (
            select(
                Hospital_Year.state.label("bundesland"),
                Diagnosis.icd_code,
                term_subq.c.term,
                func.sum(Department_Diagnosis_Year.case_amount).label("total_cases"),
            )
            # hospital
            .where(Hospital_Year.year == year)  # get all hospitals for a given year
            .where(Hospital_Year.state.isnot(None))
            # joins
            .join(
                Department, Department.hospital_id == Hospital_Year.hospital_id
            )  # get all departments of the hospital
            .join(
                Department_Year,
                and_(  # get all department years for
                    Department_Year.department_id
                    == Department.id,  # specific department
                    Department_Year.year == year,  # specific year
                ),
            )
            .join(
                Department_Diagnosis_Year,
                Department_Diagnosis_Year.department_year_id == Department_Year.id,
            )  # all diagnoses from this department in this year
            .where(Department_Diagnosis_Year.case_amount.isnot(None))
            # Diagnosis + Term
            .join(
                Diagnosis, Diagnosis.id == Department_Diagnosis_Year.diagnosis_id
            )  # get all diagnoses from mapping table
            .outerjoin(
                term_subq, term_subq.c.icd_id == Diagnosis.id
            )  # get all terms for diagnosis
            # Aggregation
            .group_by(Hospital_Year.state, Diagnosis.icd_code, term_subq.c.term)
            .order_by(
                Hospital_Year.state,
                func.sum(Department_Diagnosis_Year.case_amount).desc(),
            )
        )
        if icd_codes:
            q = q.where(
                Diagnosis.icd_code.in_(icd_codes)
            )  # get stats for user given icd codes
        result = await self.db.execute(q)
        return result.all()

    async def get_bundeslaender_top_procedures(
        self,
        year: int,
        ops_codes: Optional[list[str]] = None,
    ):
        term_subq = _procedure_term_subq()
        q = (
            select(
                Hospital_Year.state.label("bundesland"),
                Procedure.ops_code,
                term_subq.c.term,
                func.sum(Department_Procedure_Year.case_amount).label("total_cases"),
            )
            # hospital
            .where(Hospital_Year.year == year)
            .where(Hospital_Year.state.isnot(None))
            # joins
            .join(Department, Department.hospital_id == Hospital_Year.hospital_id)
            .join(
                Department_Year,
                and_(
                    Department_Year.department_id == Department.id,
                    Department_Year.year == year,
                ),
            )
            .join(
                Department_Procedure_Year,
                Department_Procedure_Year.department_year_id == Department_Year.id,
            )
            .where(Department_Procedure_Year.case_amount.isnot(None))
            # procedure + term
            .join(Procedure, Procedure.id == Department_Procedure_Year.procedure_id)
            .outerjoin(term_subq, term_subq.c.procedure_id == Procedure.id)
            # aggregation
            .group_by(Hospital_Year.state, Procedure.ops_code, term_subq.c.term)
            .order_by(
                Hospital_Year.state,
                func.sum(Department_Procedure_Year.case_amount).desc(),
            )
        )
        if ops_codes:
            q = q.where(Procedure.ops_code.in_(ops_codes))
        result = await self.db.execute(q)
        return result.all()
