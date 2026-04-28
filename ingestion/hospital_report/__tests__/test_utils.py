import pytest
from types import SimpleNamespace
from pathlib import Path

from ingestion.hospital_report.utils.dto_versioning import dto_class_for_year
from ingestion.hospital_report.utils.generate_file_hash import generate_file_hash
from ingestion.hospital_report.utils.adress_from_dto import (
    Address,
    extract_address_from_dto,
    format_address_for_geocoding,
)
from ingestion.hospital_report.types.dto import (
    HospitalReportDTOV1,
    HospitalReportDTOV2,
    HospitalReportDTOV3,
    HospitalReportDTOV4,
    HospitalReportDTOV5,
)


# ------------------------------------------------------------------
# dto_class_for_year
# ------------------------------------------------------------------

class TestDtoClassForYear:
    def test_2008_returns_v1(self):
        assert dto_class_for_year(2008) is HospitalReportDTOV1

    def test_2010_returns_v1(self):
        assert dto_class_for_year(2010) is HospitalReportDTOV1

    def test_2012_returns_v2(self):
        assert dto_class_for_year(2012) is HospitalReportDTOV2

    def test_2013_returns_v2(self):
        assert dto_class_for_year(2013) is HospitalReportDTOV2

    def test_2014_returns_v3(self):
        assert dto_class_for_year(2014) is HospitalReportDTOV3

    def test_2016_returns_v3(self):
        assert dto_class_for_year(2016) is HospitalReportDTOV3

    def test_2018_returns_v4(self):
        assert dto_class_for_year(2018) is HospitalReportDTOV4

    def test_2020_returns_v5(self):
        assert dto_class_for_year(2020) is HospitalReportDTOV5

    def test_2024_returns_v5(self):
        assert dto_class_for_year(2024) is HospitalReportDTOV5


# ------------------------------------------------------------------
# generate_file_hash
# ------------------------------------------------------------------

class TestGenerateFileHash:
    def test_returns_sha256_hex_string(self, tmp_path: Path):
        f = tmp_path / "test.json"
        f.write_text('{"key": "value"}')

        result = generate_file_hash(f)

        assert isinstance(result, str)
        assert len(result) == 64
        assert all(c in "0123456789abcdef" for c in result)

    def test_same_content_same_hash(self, tmp_path: Path):
        f1 = tmp_path / "a.json"
        f2 = tmp_path / "b.json"
        f1.write_text("hello")
        f2.write_text("hello")

        assert generate_file_hash(f1) == generate_file_hash(f2)

    def test_different_content_different_hash(self, tmp_path: Path):
        f1 = tmp_path / "a.json"
        f2 = tmp_path / "b.json"
        f1.write_text("hello")
        f2.write_text("world")

        assert generate_file_hash(f1) != generate_file_hash(f2)


# ------------------------------------------------------------------
# format_address_for_geocoding
# ------------------------------------------------------------------

class TestFormatAddressForGeocoding:
    def test_full_address(self):
        a = Address("Musterstraße", "1", "10115", "Berlin")
        result = format_address_for_geocoding(a)
        assert result == "Musterstraße 1, 10115 Berlin, Germany"

    def test_missing_house_number(self):
        a = Address("Musterstraße", None, "10115", "Berlin")
        result = format_address_for_geocoding(a)
        assert "Musterstraße" in result
        assert "10115 Berlin" in result

    def test_all_none_still_returns_germany(self):
        a = Address(None, None, None, None)
        result = format_address_for_geocoding(a)
        assert "Germany" in result


# ------------------------------------------------------------------
# extract_address_from_dto  (via SimpleNamespace mocks)
# ------------------------------------------------------------------

class TestExtractAddressFromDto:
    def _v1_dto(self):
        ha = SimpleNamespace(Strasse="Bergstr.", Hausnummer="5", Postleitzahl="80333", Ort="München")
        kontakt = SimpleNamespace(Hausanschrift=ha, Telefon=None, URL=None, Email=None)
        q = SimpleNamespace(Kontaktdaten=kontakt)
        return SimpleNamespace(Qualitaetsbericht=q)

    def _v2_dto(self):
        ha = SimpleNamespace(Strasse="Hauptstr.", Hausnummer="10", Postleitzahl="20095", Ort="Hamburg")
        k = SimpleNamespace(Hausanschrift=ha, IK=None, Name=None, Telefon=None, URL=None, Email=None)
        kh = SimpleNamespace(Kontaktdaten=k)
        q = SimpleNamespace(Kontaktdaten=None, Krankenhaus=kh)
        return SimpleNamespace(Qualitaetsbericht=q)

    def test_v1_extracts_street_and_town(self):
        dto = self._v1_dto()
        addr = extract_address_from_dto(dto)
        assert addr.street == "Bergstr."
        assert addr.town == "München"
        assert addr.postal_code == "80333"

    def test_v2_extracts_from_hausanschrift(self):
        dto = self._v2_dto()
        addr = extract_address_from_dto(dto)
        assert addr.street == "Hauptstr."
        assert addr.town == "Hamburg"

    def test_returns_none_fields_when_no_match(self):
        q = SimpleNamespace(Kontaktdaten=None, Krankenhaus=None)
        dto = SimpleNamespace(Qualitaetsbericht=q)
        addr = extract_address_from_dto(dto)
        assert addr == Address(None, None, None, None)
