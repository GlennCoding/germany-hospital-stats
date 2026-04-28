import json
import pytest
from pathlib import Path
from unittest.mock import MagicMock, patch

from ingestion.hospital_report.HostpitalReportIngestion import HostpitalReportIngestion
from ingestion.hospital_report.exceptions import MappingError, ValidationError


def _make_ingestion(tmp_path: Path, content: dict | None = None) -> HostpitalReportIngestion:
    """Create a real HostpitalReportIngestion with a temp JSON file and mocked DB."""
    f = tmp_path / "260100318-00-2022-xml.json"
    f.write_text(json.dumps(content or {}))
    db = MagicMock()
    return HostpitalReportIngestion(f, db)


# ------------------------------------------------------------------
# _load_json / __init__
# ------------------------------------------------------------------

class TestLoadJson:
    def test_loads_valid_json(self, tmp_path: Path):
        ingestion = _make_ingestion(tmp_path, {"key": "value"})
        assert ingestion.hospital_report_dto == {"key": "value"}

    def test_raises_mapping_error_on_invalid_json(self, tmp_path: Path):
        f = tmp_path / "260100318-00-2022-xml.json"
        f.write_bytes(b"\xff\xfe invalid")
        db = MagicMock()
        with pytest.raises(MappingError):
            HostpitalReportIngestion(f, db)


# ------------------------------------------------------------------
# _extract_year
# ------------------------------------------------------------------

class TestExtractYear:
    def test_extracts_year_from_filename(self, tmp_path: Path):
        ingestion = _make_ingestion(tmp_path)
        assert ingestion._extract_year("260100318-00-2022-xml.json") == 2022

    def test_extracts_different_year(self, tmp_path: Path):
        ingestion = _make_ingestion(tmp_path)
        assert ingestion._extract_year("999999999-00-2016-xml.json") == 2016

    def test_raises_mapping_error_on_bad_filename(self, tmp_path: Path):
        ingestion = _make_ingestion(tmp_path)
        with pytest.raises(MappingError):
            ingestion._extract_year("no-year-here.json")


# ------------------------------------------------------------------
# _validate
# ------------------------------------------------------------------

class TestValidate:
    def test_raises_validation_error_on_empty_dict(self, tmp_path: Path):
        ingestion = _make_ingestion(tmp_path)
        with pytest.raises(ValidationError):
            ingestion._validate({}, year=2022)

    def test_raises_validation_error_on_wrong_type(self, tmp_path: Path):
        ingestion = _make_ingestion(tmp_path)
        with pytest.raises(ValidationError):
            ingestion._validate("not a dict", year=2016)


# ------------------------------------------------------------------
# _already_ingested
# ------------------------------------------------------------------

class TestAlreadyIngested:
    def test_returns_false_when_no_log_found(self, tmp_path: Path):
        ingestion = _make_ingestion(tmp_path)
        ingestion.db.query.return_value.filter.return_value.first.return_value = None
        assert ingestion._already_ingested("somehash") is False

    def test_returns_true_when_log_exists(self, tmp_path: Path):
        ingestion = _make_ingestion(tmp_path)
        ingestion.db.query.return_value.filter.return_value.first.return_value = MagicMock()
        assert ingestion._already_ingested("somehash") is True
