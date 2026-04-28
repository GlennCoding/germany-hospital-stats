import pytest
from unittest.mock import AsyncMock, MagicMock
from fastapi import HTTPException

from backend.modules.procedure.service import ProcedureService
from backend.modules.procedure.types.dto import ProcedureDTO, ProcedureSearchResultDTO


def _make_repo():
    return AsyncMock()


def _make_search_row(ops_code="5-470", term="Appendektomie"):
    row = MagicMock()
    row.ops_code = ops_code
    row.term = term
    return row


def _make_procedure_row(id=1, ops_code="5-470", term="Appendektomie"):
    procedure = MagicMock()
    procedure.id = id
    procedure.ops_code = ops_code

    row = MagicMock()
    row.Procedure = procedure
    row.term = term
    return row


# ------------------------------------------------------------------
# search
# ------------------------------------------------------------------

class TestSearch:
    async def test_returns_search_result_list(self):
        repo = _make_repo()
        repo.search.return_value = [_make_search_row()]

        service = ProcedureService(repo)
        result = await service.search("appendek", limit=10)

        assert len(result) == 1
        assert isinstance(result[0], ProcedureSearchResultDTO)
        assert result[0].ops_code == "5-470"

    async def test_strips_whitespace_and_builds_pattern(self):
        repo = _make_repo()
        repo.search.return_value = []

        service = ProcedureService(repo)
        await service.search("  katheter  ", limit=5)

        repo.search.assert_awaited_once_with(pattern="%katheter%", limit=5)

    async def test_returns_empty_list_on_no_match(self):
        repo = _make_repo()
        repo.search.return_value = []

        service = ProcedureService(repo)
        result = await service.search("xyznotfound", limit=10)

        assert result == []


# ------------------------------------------------------------------
# get_by_ops_code
# ------------------------------------------------------------------

class TestGetByOpsCode:
    async def test_returns_procedure_dto(self):
        repo = _make_repo()
        repo.get_by_ops_code.return_value = [
            _make_procedure_row(term="Appendektomie"),
            _make_procedure_row(term="Blinddarmentfernung"),
        ]

        service = ProcedureService(repo)
        result = await service.get_by_ops_code("5-470")

        assert isinstance(result, ProcedureDTO)
        assert result.ops_code == "5-470"
        assert "Appendektomie" in result.terms
        assert "Blinddarmentfernung" in result.terms

    async def test_excludes_none_terms(self):
        repo = _make_repo()
        repo.get_by_ops_code.return_value = [
            _make_procedure_row(term="Appendektomie"),
            _make_procedure_row(term=None),
        ]

        service = ProcedureService(repo)
        result = await service.get_by_ops_code("5-470")

        assert None not in result.terms
        assert len(result.terms) == 1

    async def test_raises_404_when_not_found(self):
        repo = _make_repo()
        repo.get_by_ops_code.return_value = []

        service = ProcedureService(repo)

        with pytest.raises(HTTPException) as exc:
            await service.get_by_ops_code("9-999")

        assert exc.value.status_code == 404
