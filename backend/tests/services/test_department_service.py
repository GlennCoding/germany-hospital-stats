import pytest
from unittest.mock import AsyncMock, MagicMock
from fastapi import HTTPException

from backend.modules.department.service import DepartmentService
from backend.modules.department.types.dto import DepartmentYearDTO, DepartmentTrendPointDTO


def _make_repo():
    return AsyncMock()


def _make_dept_row(dept_id=1, dy_id=10, year=2022, inpatient_cases=500):
    dept = MagicMock()
    dept.id = dept_id
    dept.classification_number = 2400

    dy = MagicMock()
    dy.id = dy_id
    dy.name = "Innere Medizin"
    dy.year = year
    dy.inpatient_cases = inpatient_cases

    row = MagicMock()
    row.Department = dept
    row.Department_Year = dy
    return row


def _make_trend_row(year=2022, inpatient_cases=500):
    row = MagicMock()
    row._mapping = {"year": year, "inpatient_cases": inpatient_cases}
    return row


# ------------------------------------------------------------------
# get_departments_for_hospital_year
# ------------------------------------------------------------------

class TestGetDepartmentsForHospitalYear:
    async def test_returns_department_year_dto_list(self):
        repo = _make_repo()
        row = _make_dept_row()
        repo.get_by_hospital_and_year.return_value = [row]
        repo.get_top_diagnoses.return_value = []
        repo.get_top_procedures.return_value = []

        service = DepartmentService(repo)
        result = await service.get_departments_for_hospital_year(hospital_id=1, year=2022)

        assert len(result) == 1
        assert isinstance(result[0], DepartmentYearDTO)
        assert result[0].year == 2022
        assert result[0].name == "Innere Medizin"

    async def test_raises_404_when_no_departments(self):
        repo = _make_repo()
        repo.get_by_hospital_and_year.return_value = []

        service = DepartmentService(repo)

        with pytest.raises(HTTPException) as exc:
            await service.get_departments_for_hospital_year(hospital_id=1, year=2022)

        assert exc.value.status_code == 404

    async def test_top_diagnoses_and_procedures_are_included(self):
        repo = _make_repo()
        row = _make_dept_row()
        repo.get_by_hospital_and_year.return_value = [row]

        diag_row = MagicMock()
        diag_row.icd_code = "A09"
        diag_row.term = "Gastroenteritis"
        diag_row.total_cases = 120

        proc_row = MagicMock()
        proc_row.ops_code = "5-470"
        proc_row.term = "Appendektomie"
        proc_row.total_cases = 80

        repo.get_top_diagnoses.return_value = [diag_row]
        repo.get_top_procedures.return_value = [proc_row]

        service = DepartmentService(repo)
        result = await service.get_departments_for_hospital_year(hospital_id=1, year=2022)

        dept = result[0]
        assert len(dept.top_diagnoses) == 1
        assert dept.top_diagnoses[0].icd_code == "A09"
        assert len(dept.top_procedures) == 1
        assert dept.top_procedures[0].ops_code == "5-470"

    async def test_multiple_departments_returned(self):
        repo = _make_repo()
        rows = [_make_dept_row(dept_id=1, dy_id=10), _make_dept_row(dept_id=2, dy_id=11)]
        repo.get_by_hospital_and_year.return_value = rows
        repo.get_top_diagnoses.return_value = []
        repo.get_top_procedures.return_value = []

        service = DepartmentService(repo)
        result = await service.get_departments_for_hospital_year(hospital_id=1, year=2022)

        assert len(result) == 2


# ------------------------------------------------------------------
# get_department_trend
# ------------------------------------------------------------------

class TestGetDepartmentTrend:
    async def test_returns_trend_point_list(self):
        repo = _make_repo()
        repo.get_trend.return_value = [
            _make_trend_row(2021, 400),
            _make_trend_row(2022, 500),
        ]

        service = DepartmentService(repo)
        result = await service.get_department_trend(department_id=1)

        assert len(result) == 2
        assert all(isinstance(r, DepartmentTrendPointDTO) for r in result)
        assert result[1].year == 2022
        assert result[1].inpatient_cases == 500

    async def test_raises_404_when_no_trend_data(self):
        repo = _make_repo()
        repo.get_trend.return_value = []

        service = DepartmentService(repo)

        with pytest.raises(HTTPException) as exc:
            await service.get_department_trend(department_id=99)

        assert exc.value.status_code == 404
