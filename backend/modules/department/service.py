from typing import Optional
from fastapi import HTTPException

from backend.modules.department.repository import DepartmentRepository
from backend.modules.department.types.dto import (
    DepartmentYearDTO,
    DepartmentTrendPointDTO,
    TopDiagnosisDTO,
    TopProcedureDTO,
)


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


class DepartmentService:

    def __init__(self, repo: DepartmentRepository):
        self.repo = repo

    async def get_departments_for_hospital_year(
        self,
        hospital_id: int,
        year: int,
        limit: int = 3,
    ) -> list[DepartmentYearDTO]:
        rows = await self.repo.get_by_hospital_and_year(hospital_id, year)

        if not rows:
            raise HTTPException(
                status_code=404,
                detail=f"No departments found for hospital {hospital_id} in {year}",
            )

        result = []
        for row in rows:
            dept = row.Department
            dy = row.Department_Year

            top_diagnoses = await self.repo.get_top_diagnoses(dy.id, limit=limit)
            top_procedures = await self.repo.get_top_procedures(dy.id, limit=limit)

            result.append(DepartmentYearDTO(
                department_year_id=dy.id,
                department_id=dept.id,
                classification_number=dept.classification_number,
                name=dy.name,
                year=dy.year,
                inpatient_cases=dy.inpatient_cases,
                top_diagnoses=[_to_top_diagnosis(r) for r in top_diagnoses],
                top_procedures=[_to_top_procedure(r) for r in top_procedures],
            ))

        return result

    async def get_department_trend(self, department_id: int) -> list[DepartmentTrendPointDTO]:
        rows = await self.repo.get_trend(department_id)
        if not rows:
            raise HTTPException(status_code=404, detail=f"Department {department_id} not found")
        return [DepartmentTrendPointDTO(**r._mapping) for r in rows]