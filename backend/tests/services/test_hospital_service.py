import pytest
from unittest.mock import AsyncMock, MagicMock

from backend.modules.hospital.service import HospitalService
from backend.modules.hospital.exceptions import (
    HospitalNotFound,
    HospitalYearNotFound,
    InvalidCoordinates,
)
from backend.modules.hospital.types.dto import (
    HospitalDetailDTO,
    HospitalYearDTO,
    HospitalMapDTO,
    NearestHospitalDTO,
    RadiusResultDTO,
    TrendPointDTO,
)


def _make_hospital(id=1, ik_number=260100318):
    h = MagicMock()
    h.id = id
    h.ik_number = ik_number
    return h


def _make_hospital_year(
    id=10,
    hospital_id=1,
    name="Testklinik",
    year=2022,
    latitude=52.5,
    longitude=13.4,
    town="Berlin",
    state="Berlin",
    street="Musterstr.",
    house_number="1",
    postal_code="10115",
    phone_number="030123",
    website_url="http://example.com",
    email="info@example.com",
    bed_count=100,
    inpatient_cases=5000,
    partial_inpatient_cases=200,
    outpatient_cases=3000,
):
    hy = MagicMock()
    hy.id = id
    hy.hospital_id = hospital_id
    hy.name = name
    hy.year = year
    hy.latitude = latitude
    hy.longitude = longitude
    hy.town = town
    hy.state = state
    hy.street = street
    hy.house_number = house_number
    hy.postal_code = postal_code
    hy.phone_number = phone_number
    hy.website_url = website_url
    hy.email = email
    hy.bed_count = bed_count
    hy.inpatient_cases = inpatient_cases
    hy.partial_inpatient_cases = partial_inpatient_cases
    hy.outpatient_cases = outpatient_cases
    return hy


def _make_repo():
    return AsyncMock()


# ------------------------------------------------------------------
# get_hospital
# ------------------------------------------------------------------

class TestGetHospital:
    async def test_returns_detail_dto(self):
        repo = _make_repo()
        hospital = _make_hospital()
        repo.get_by_id.return_value = hospital

        service = HospitalService(repo)
        result = await service.get_hospital(1)

        assert isinstance(result, HospitalDetailDTO)
        assert result.id == 1
        assert result.ik_number == 260100318

    async def test_raises_not_found(self):
        repo = _make_repo()
        repo.get_by_id.return_value = None

        service = HospitalService(repo)

        with pytest.raises(HospitalNotFound):
            await service.get_hospital(99)


# ------------------------------------------------------------------
# get_hospital_year
# ------------------------------------------------------------------

class TestGetHospitalYear:
    async def test_returns_year_dto(self):
        repo = _make_repo()
        repo.get_by_id.return_value = _make_hospital()
        repo.get_year.return_value = _make_hospital_year()

        service = HospitalService(repo)
        result = await service.get_hospital_year(1, 2022)

        assert isinstance(result, HospitalYearDTO)
        assert result.year == 2022
        assert result.ik_number == 260100318

    async def test_raises_hospital_not_found(self):
        repo = _make_repo()
        repo.get_by_id.return_value = None

        service = HospitalService(repo)

        with pytest.raises(HospitalNotFound):
            await service.get_hospital_year(99, 2022)

    async def test_raises_year_not_found(self):
        repo = _make_repo()
        repo.get_by_id.return_value = _make_hospital()
        repo.get_year.return_value = None

        service = HospitalService(repo)

        with pytest.raises(HospitalYearNotFound):
            await service.get_hospital_year(1, 1990)


# ------------------------------------------------------------------
# get_hospital_years
# ------------------------------------------------------------------

class TestGetHospitalYears:
    async def test_returns_list(self):
        repo = _make_repo()
        repo.get_by_id.return_value = _make_hospital()
        repo.get_years.return_value = [_make_hospital_year(year=2022), _make_hospital_year(id=11, year=2021)]

        service = HospitalService(repo)
        result = await service.get_hospital_years(1)

        assert len(result) == 2
        assert all(isinstance(r, HospitalYearDTO) for r in result)

    async def test_raises_hospital_not_found(self):
        repo = _make_repo()
        repo.get_by_id.return_value = None

        service = HospitalService(repo)

        with pytest.raises(HospitalNotFound):
            await service.get_hospital_years(99)


# ------------------------------------------------------------------
# get_latest_year
# ------------------------------------------------------------------

class TestGetLatestYear:
    async def test_returns_year_dto(self):
        repo = _make_repo()
        repo.get_by_id.return_value = _make_hospital()
        repo.get_latest_year.return_value = _make_hospital_year(year=2024)

        service = HospitalService(repo)
        result = await service.get_latest_year(1)

        assert isinstance(result, HospitalYearDTO)
        assert result.year == 2024

    async def test_raises_year_not_found_when_no_data(self):
        repo = _make_repo()
        repo.get_by_id.return_value = _make_hospital()
        repo.get_latest_year.return_value = None

        service = HospitalService(repo)

        with pytest.raises(HospitalYearNotFound):
            await service.get_latest_year(1)


# ------------------------------------------------------------------
# get_available_years
# ------------------------------------------------------------------

class TestGetAvailableYears:
    async def test_returns_year_list(self):
        repo = _make_repo()
        repo.get_available_years.return_value = [2023, 2022, 2021]

        service = HospitalService(repo)
        result = await service.get_available_years()

        assert result == [2023, 2022, 2021]


# ------------------------------------------------------------------
# get_map_hospitals
# ------------------------------------------------------------------

class TestGetMapHospitals:
    async def test_returns_map_dto_list(self):
        repo = _make_repo()
        hy = _make_hospital_year()
        repo.get_map_hospitals.return_value = [(hy, 260100318)]

        service = HospitalService(repo)
        result = await service.get_map_hospitals(year=2022, town=None, state=None, postal_code=None)

        assert len(result) == 1
        assert isinstance(result[0], HospitalMapDTO)
        assert result[0].ik_number == 260100318

    async def test_passes_filters_to_repo(self):
        repo = _make_repo()
        repo.get_map_hospitals.return_value = []

        service = HospitalService(repo)
        await service.get_map_hospitals(year=2022, town="Berlin", state="Berlin", postal_code="10115")

        repo.get_map_hospitals.assert_awaited_once_with(
            year=2022, town="Berlin", state="Berlin", postal_code="10115"
        )


# ------------------------------------------------------------------
# search
# ------------------------------------------------------------------

class TestSearch:
    async def test_returns_map_dto_list(self):
        repo = _make_repo()
        hy = _make_hospital_year()
        repo.search.return_value = [(hy, 260100318)]

        service = HospitalService(repo)
        result = await service.search("Berlin", year=2022, limit=10)

        assert len(result) == 1
        assert isinstance(result[0], HospitalMapDTO)

    async def test_strips_whitespace_from_query(self):
        repo = _make_repo()
        repo.search.return_value = []

        service = HospitalService(repo)
        await service.search("  Berlin  ", year=None, limit=5)

        repo.search.assert_awaited_once_with(pattern="%Berlin%", year=None, limit=5)


# ------------------------------------------------------------------
# get_nearest
# ------------------------------------------------------------------

class TestGetNearest:
    async def test_returns_nearest_dto_list(self):
        repo = _make_repo()
        hy = _make_hospital_year()
        repo.get_nearest.return_value = [(hy, 260100318, 1234.5)]

        service = HospitalService(repo)
        result = await service.get_nearest(lat=52.5, lon=13.4, year=None, limit=5)

        assert len(result) == 1
        assert isinstance(result[0], NearestHospitalDTO)
        assert result[0].distance_m == 1234.5

    async def test_raises_invalid_coords_lat_out_of_range(self):
        service = HospitalService(_make_repo())

        with pytest.raises(InvalidCoordinates):
            await service.get_nearest(lat=91.0, lon=13.4, year=None, limit=5)

    async def test_raises_invalid_coords_lon_out_of_range(self):
        service = HospitalService(_make_repo())

        with pytest.raises(InvalidCoordinates):
            await service.get_nearest(lat=52.5, lon=181.0, year=None, limit=5)


# ------------------------------------------------------------------
# get_in_radius
# ------------------------------------------------------------------

class TestGetInRadius:
    async def test_returns_radius_result_dto(self):
        repo = _make_repo()
        hy = _make_hospital_year()
        repo.get_in_radius.return_value = ([(hy, 260100318, 800.0)], 1)

        service = HospitalService(repo)
        result = await service.get_in_radius(lat=52.5, lon=13.4, radius_km=5.0, year=2022)

        assert isinstance(result, RadiusResultDTO)
        assert result.total == 1
        assert result.radius_km == 5.0
        assert len(result.results) == 1

    async def test_raises_invalid_coords(self):
        service = HospitalService(_make_repo())

        with pytest.raises(InvalidCoordinates):
            await service.get_in_radius(lat=-91.0, lon=0.0, radius_km=10.0, year=None)


# ------------------------------------------------------------------
# get_trend
# ------------------------------------------------------------------

class TestGetTrend:
    async def test_returns_trend_point_list(self):
        repo = _make_repo()
        repo.get_by_id.return_value = _make_hospital()

        row = MagicMock()
        row._mapping = {
            "year": 2022,
            "bed_count": 100,
            "inpatient_cases": 5000,
            "partial_inpatient_cases": 200,
            "outpatient_cases": 3000,
        }
        repo.get_trend.return_value = [row]

        service = HospitalService(repo)
        result = await service.get_trend(1)

        assert len(result) == 1
        assert isinstance(result[0], TrendPointDTO)
        assert result[0].year == 2022

    async def test_raises_hospital_not_found(self):
        repo = _make_repo()
        repo.get_by_id.return_value = None

        service = HospitalService(repo)

        with pytest.raises(HospitalNotFound):
            await service.get_trend(99)


# ------------------------------------------------------------------
# _validate_coords (static)
# ------------------------------------------------------------------

class TestValidateCoords:
    def test_valid_coords_no_exception(self):
        HospitalService._validate_coords(0.0, 0.0)
        HospitalService._validate_coords(-90.0, -180.0)
        HospitalService._validate_coords(90.0, 180.0)

    def test_invalid_lat_raises(self):
        with pytest.raises(InvalidCoordinates):
            HospitalService._validate_coords(90.1, 0.0)

    def test_invalid_lon_raises(self):
        with pytest.raises(InvalidCoordinates):
            HospitalService._validate_coords(0.0, -180.1)
