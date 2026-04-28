import pytest
from unittest.mock import AsyncMock, MagicMock
from fastapi import HTTPException

from backend.modules.diagnosis.service import DiagnosisService
from backend.modules.diagnosis.types.dto import DiagnosisDTO, DiagnosisSearchResultDTO


def _make_repo():
    return AsyncMock()


def _make_search_row(icd_code="A09", term="Gastroenteritis"):
    row = MagicMock()
    row.icd_code = icd_code
    row.term = term
    return row


def _make_diagnosis_row(id=1, icd_code="A09", term="Gastroenteritis"):
    diagnosis = MagicMock()
    diagnosis.id = id
    diagnosis.icd_code = icd_code

    row = MagicMock()
    row.Diagnosis = diagnosis
    row.term = term
    return row


# ------------------------------------------------------------------
# search
# ------------------------------------------------------------------

class TestSearch:
    async def test_returns_search_result_list(self):
        repo = _make_repo()
        repo.search.return_value = [_make_search_row()]

        service = DiagnosisService(repo)
        result = await service.search("gastro", limit=10)

        assert len(result) == 1
        assert isinstance(result[0], DiagnosisSearchResultDTO)
        assert result[0].icd_code == "A09"

    async def test_strips_whitespace_and_builds_pattern(self):
        repo = _make_repo()
        repo.search.return_value = []

        service = DiagnosisService(repo)
        await service.search("  diabetes  ", limit=5)

        repo.search.assert_awaited_once_with(pattern="%diabetes%", limit=5)

    async def test_returns_empty_list_on_no_match(self):
        repo = _make_repo()
        repo.search.return_value = []

        service = DiagnosisService(repo)
        result = await service.search("xyznotfound", limit=10)

        assert result == []


# ------------------------------------------------------------------
# get_by_icd_code
# ------------------------------------------------------------------

class TestGetByIcdCode:
    async def test_returns_diagnosis_dto(self):
        repo = _make_repo()
        repo.get_by_icd_code.return_value = [
            _make_diagnosis_row(term="Gastroenteritis"),
            _make_diagnosis_row(term="Diarrhoe"),
        ]

        service = DiagnosisService(repo)
        result = await service.get_by_icd_code("A09")

        assert isinstance(result, DiagnosisDTO)
        assert result.icd_code == "A09"
        assert "Gastroenteritis" in result.terms
        assert "Diarrhoe" in result.terms

    async def test_excludes_none_terms(self):
        repo = _make_repo()
        row_with_term = _make_diagnosis_row(term="Gastroenteritis")
        row_without_term = _make_diagnosis_row(term=None)
        repo.get_by_icd_code.return_value = [row_with_term, row_without_term]

        service = DiagnosisService(repo)
        result = await service.get_by_icd_code("A09")

        assert None not in result.terms
        assert len(result.terms) == 1

    async def test_raises_404_when_not_found(self):
        repo = _make_repo()
        repo.get_by_icd_code.return_value = []

        service = DiagnosisService(repo)

        with pytest.raises(HTTPException) as exc:
            await service.get_by_icd_code("Z99")

        assert exc.value.status_code == 404
