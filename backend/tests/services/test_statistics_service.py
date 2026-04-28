import pytest
from unittest.mock import AsyncMock, MagicMock

from backend.modules.statistics.service import StatisticsService, _determine_scope
from backend.modules.statistics.types.dto import StatsScopeDTO, BundeslandStatsDTO


def _make_repo():
    return AsyncMock()


def _make_agg_row(
    hospital_count=10,
    total_beds=1000,
    avg_beds=100.0,
    total_inpatient=50000,
    avg_inpatient=5000.0,
    total_partial_inpatient=2000,
    total_outpatient=30000,
    avg_outpatient=3000.0,
):
    row = MagicMock()
    row.hospital_count = hospital_count
    row.total_beds = total_beds
    row.avg_beds = avg_beds
    row.total_inpatient = total_inpatient
    row.avg_inpatient = avg_inpatient
    row.total_partial_inpatient = total_partial_inpatient
    row.total_outpatient = total_outpatient
    row.avg_outpatient = avg_outpatient
    return row


def _make_diag_row(icd_code="A09", term="Gastroenteritis", total_cases=500, bundesland=None):
    row = MagicMock()
    row.icd_code = icd_code
    row.term = term
    row.total_cases = total_cases
    row.bundesland = bundesland
    return row


def _make_proc_row(ops_code="5-470", term="Appendektomie", total_cases=300, bundesland=None):
    row = MagicMock()
    row.ops_code = ops_code
    row.term = term
    row.total_cases = total_cases
    row.bundesland = bundesland
    return row


# ------------------------------------------------------------------
# _determine_scope (pure function)
# ------------------------------------------------------------------

class TestDetermineScope:
    def test_hospital_takes_priority(self):
        assert _determine_scope("Bayern", "München", 48.1, 11.6, 10.0, hospital_id=1) == "hospital"

    def test_radius_when_coords_and_radius_given(self):
        assert _determine_scope(None, None, 48.1, 11.6, 10.0, hospital_id=None) == "radius"

    def test_bundesland_scope(self):
        assert _determine_scope("Bayern", None, None, None, None, hospital_id=None) == "bundesland"

    def test_town_scope(self):
        assert _determine_scope(None, "München", None, None, None, hospital_id=None) == "town"

    def test_national_when_no_filter(self):
        assert _determine_scope(None, None, None, None, None, hospital_id=None) == "national"


# ------------------------------------------------------------------
# get_stats
# ------------------------------------------------------------------

class TestGetStats:
    async def test_returns_stats_scope_dto(self):
        repo = _make_repo()
        repo.get_hospital_aggregates.return_value = _make_agg_row()
        repo.get_top_diagnoses.return_value = [_make_diag_row()]
        repo.get_top_procedures.return_value = [_make_proc_row()]

        service = StatisticsService(repo)
        result = await service.get_stats(year=2022)

        assert isinstance(result, StatsScopeDTO)
        assert result.year == 2022
        assert result.scope == "national"
        assert result.hospital_count == 10

    async def test_scope_is_bundesland(self):
        repo = _make_repo()
        repo.get_hospital_aggregates.return_value = _make_agg_row(hospital_count=5)
        repo.get_top_diagnoses.return_value = []
        repo.get_top_procedures.return_value = []

        service = StatisticsService(repo)
        result = await service.get_stats(year=2022, bundesland="Bayern")

        assert result.scope == "bundesland"
        assert result.bundesland == "Bayern"

    async def test_scope_is_hospital(self):
        repo = _make_repo()
        repo.get_hospital_aggregates.return_value = _make_agg_row(hospital_count=1)
        repo.get_top_diagnoses.return_value = []
        repo.get_top_procedures.return_value = []

        service = StatisticsService(repo)
        result = await service.get_stats(year=2022, hospital_id=42)

        assert result.scope == "hospital"
        assert result.hospital_id == 42

    async def test_top_diagnoses_and_procedures_mapped(self):
        repo = _make_repo()
        repo.get_hospital_aggregates.return_value = _make_agg_row()
        repo.get_top_diagnoses.return_value = [_make_diag_row("A09", "Gastroenteritis", 500)]
        repo.get_top_procedures.return_value = [_make_proc_row("5-470", "Appendektomie", 300)]

        service = StatisticsService(repo)
        result = await service.get_stats(year=2022)

        assert len(result.top_diagnoses) == 1
        assert result.top_diagnoses[0].icd_code == "A09"
        assert len(result.top_procedures) == 1
        assert result.top_procedures[0].ops_code == "5-470"

    async def test_avg_values_are_rounded(self):
        repo = _make_repo()
        repo.get_hospital_aggregates.return_value = _make_agg_row(avg_beds=100.678, avg_inpatient=5000.123, avg_outpatient=3000.456)
        repo.get_top_diagnoses.return_value = []
        repo.get_top_procedures.return_value = []

        service = StatisticsService(repo)
        result = await service.get_stats(year=2022)

        assert result.avg_beds == round(100.678, 1)
        assert result.avg_inpatient_cases == round(5000.123, 1)
        assert result.avg_outpatient_cases == round(3000.456, 1)

    async def test_none_hospital_count_becomes_zero(self):
        repo = _make_repo()
        repo.get_hospital_aggregates.return_value = _make_agg_row(hospital_count=None)
        repo.get_top_diagnoses.return_value = []
        repo.get_top_procedures.return_value = []

        service = StatisticsService(repo)
        result = await service.get_stats(year=2022)

        assert result.hospital_count == 0


# ------------------------------------------------------------------
# get_bundeslaender_stats
# ------------------------------------------------------------------

class TestGetBundeslaenderStats:
    async def test_returns_bundesland_stats_list(self):
        repo = _make_repo()

        agg_row = MagicMock()
        agg_row.bundesland = "Bayern"
        agg_row.hospital_count = 5
        agg_row.total_beds = 500
        agg_row.total_inpatient = 25000
        agg_row.total_outpatient = 15000

        repo.get_bundeslaender_aggregates.return_value = [agg_row]
        repo.get_bundeslaender_top_diagnoses.return_value = [
            _make_diag_row(bundesland="Bayern")
        ]
        repo.get_bundeslaender_top_procedures.return_value = [
            _make_proc_row(bundesland="Bayern")
        ]

        service = StatisticsService(repo)
        result = await service.get_bundeslaender_stats(year=2022)

        assert len(result) == 1
        assert isinstance(result[0], BundeslandStatsDTO)
        assert result[0].bundesland == "Bayern"
        assert result[0].hospital_count == 5

    async def test_diagnoses_grouped_by_bundesland(self):
        repo = _make_repo()

        agg_bay = MagicMock()
        agg_bay.bundesland = "Bayern"
        agg_bay.hospital_count = 5
        agg_bay.total_beds = 500
        agg_bay.total_inpatient = 25000
        agg_bay.total_outpatient = 15000

        agg_nrw = MagicMock()
        agg_nrw.bundesland = "NRW"
        agg_nrw.hospital_count = 8
        agg_nrw.total_beds = 800
        agg_nrw.total_inpatient = 40000
        agg_nrw.total_outpatient = 20000

        repo.get_bundeslaender_aggregates.return_value = [agg_bay, agg_nrw]
        repo.get_bundeslaender_top_diagnoses.return_value = [
            _make_diag_row(icd_code="A09", bundesland="Bayern"),
            _make_diag_row(icd_code="J06", bundesland="NRW"),
        ]
        repo.get_bundeslaender_top_procedures.return_value = []

        service = StatisticsService(repo)
        result = await service.get_bundeslaender_stats(year=2022)

        by_bl = {r.bundesland: r for r in result}
        assert by_bl["Bayern"].top_diagnoses[0].icd_code == "A09"
        assert by_bl["NRW"].top_diagnoses[0].icd_code == "J06"

    async def test_none_hospital_count_becomes_zero(self):
        repo = _make_repo()

        agg_row = MagicMock()
        agg_row.bundesland = "Saarland"
        agg_row.hospital_count = None
        agg_row.total_beds = 100
        agg_row.total_inpatient = 5000
        agg_row.total_outpatient = 2000

        repo.get_bundeslaender_aggregates.return_value = [agg_row]
        repo.get_bundeslaender_top_diagnoses.return_value = []
        repo.get_bundeslaender_top_procedures.return_value = []

        service = StatisticsService(repo)
        result = await service.get_bundeslaender_stats(year=2022)

        assert result[0].hospital_count == 0
