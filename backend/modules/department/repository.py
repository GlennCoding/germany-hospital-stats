from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import func, select, and_
from typing import Optional

from shared.models.department_model import Department
from shared.models.department_year_model import Department_Year
from shared.models.department_diagnosis_year_model import Department_Diagnosis_Year
from shared.models.department_procedure_year_model import Department_Procedure_Year
from shared.models.diagnosis_model import Diagnosis
from shared.models.diagnosis_term_model import DiagnosisTerm
from shared.models.procedure_model import Procedure
from shared.models.procedure_term_model import ProcedureTerm


def _diagnosis_term_subq():
    """returns 1 term (least amount of chars) for given icd"""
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


class DepartmentRepository:

    def __init__(self, db: AsyncSession):
        self.db = db

    # ------------------------------------------------------------------
    # Department_Year list for a hospital in a given year
    # ------------------------------------------------------------------

    async def get_by_hospital_and_year(
        self, hospital_id: int, year: int
    ) -> list[tuple]:
        """
        Returns (Department, Department_Year) tuples for a hospital in a given year.
        """
        result = await self.db.execute(
            select(Department, Department_Year)
            .join(Department_Year, and_(
                Department_Year.department_id == Department.id,
                Department_Year.year == year,
            ))
            .where(Department.hospital_id == hospital_id)
            .order_by(Department_Year.name)
        )
        return result.all()

    # ------------------------------------------------------------------
    # Top diagnoses for a department_year
    # ------------------------------------------------------------------

    async def get_top_diagnoses(
        self, department_year_id: int, limit: int = 3
    ) -> list:
        term_subq = _diagnosis_term_subq()
        result = await self.db.execute(
            select(
                Diagnosis.icd_code,
                term_subq.c.term,
                Department_Diagnosis_Year.case_amount.label("total_cases"),
            )
            # diagnosis
            .join(Diagnosis, Diagnosis.id == Department_Diagnosis_Year.diagnosis_id)
            .outerjoin(term_subq, term_subq.c.icd_id == Diagnosis.id)
            # filter
            .where(Department_Diagnosis_Year.department_year_id == department_year_id)
            .where(Department_Diagnosis_Year.case_amount.isnot(None))
            # sort + limit
            .order_by(Department_Diagnosis_Year.case_amount.desc())
            .limit(limit)
        )
        return result.all()

    # ------------------------------------------------------------------
    # Top procedures for a department_year
    # ------------------------------------------------------------------

    async def get_top_procedures(
        self, department_year_id: int, limit: int = 3
    ) -> list:
        term_subq = _procedure_term_subq()
        result = await self.db.execute(
            select(
                Procedure.ops_code,
                term_subq.c.term,
                Department_Procedure_Year.case_amount.label("total_cases"),
            )
            # procedure
            .join(Procedure, Procedure.id == Department_Procedure_Year.procedure_id)
            .outerjoin(term_subq, term_subq.c.procedure_id == Procedure.id)
            # filter
            .where(Department_Procedure_Year.department_year_id == department_year_id)
            .where(Department_Procedure_Year.case_amount.isnot(None))
            # sort + limit
            .order_by(Department_Procedure_Year.case_amount.desc())
            .limit(limit)
        )
        return result.all()

    # ------------------------------------------------------------------
    # Trend for a single department
    # ------------------------------------------------------------------

    async def get_trend(self, department_id: int) -> list:
        result = await self.db.execute(
            select(
                Department_Year.year,
                Department_Year.inpatient_cases,
            )
            .where(Department_Year.department_id == department_id)
            .order_by(Department_Year.year)
        )
        return result.all()