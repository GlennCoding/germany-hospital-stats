from fastapi import HTTPException

from backend.modules.procedure.repository import ProcedureRepository
from backend.modules.procedure.types.dto import ProcedureDTO, ProcedureSearchResultDTO


class ProcedureService:

    def __init__(self, repo: ProcedureRepository):
        self.repo = repo

    async def search(self, query: str, limit: int) -> list[ProcedureSearchResultDTO]:
        pattern = f"%{query.strip()}%" # remove whitespace
        rows = await self.repo.search(pattern=pattern, limit=limit)
        return [
            ProcedureSearchResultDTO(ops_code=r.ops_code, term=r.term)
            for r in rows
        ]

    async def get_by_ops_code(self, ops_code: str) -> ProcedureDTO:
        rows = await self.repo.get_by_ops_code(ops_code)
        if not rows:
            raise HTTPException(status_code=404, detail=f"OPS code {ops_code} not found")
        procedure = rows[0].Procedure
        terms = [r.term for r in rows if r.term is not None]
        return ProcedureDTO(
            id=procedure.id,
            ops_code=procedure.ops_code,
            terms=terms,
        )