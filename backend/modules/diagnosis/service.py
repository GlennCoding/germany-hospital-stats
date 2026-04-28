from fastapi import HTTPException
from typing import Optional

from backend.modules.diagnosis.repository import DiagnosisRepository
from backend.modules.diagnosis.types.dto import DiagnosisDTO, DiagnosisSearchResultDTO


class DiagnosisService:

    def __init__(self, repo: DiagnosisRepository):
        self.repo = repo

    async def search(self, query: str, limit: int) -> list[DiagnosisSearchResultDTO]:
        pattern = f"%{query.strip()}%"
        rows = await self.repo.search(pattern=pattern, limit=limit)
        return [
            DiagnosisSearchResultDTO(icd_code=r.icd_code, term=r.term)
            for r in rows
        ]

    async def get_by_icd_code(self, icd_code: str) -> DiagnosisDTO:
        rows = await self.repo.get_by_icd_code(icd_code)
        if not rows:
            raise HTTPException(status_code=404, detail=f"ICD code {icd_code} not found")
        diagnosis = rows[0].Diagnosis
        terms = [r.term for r in rows if r.term is not None]
        return DiagnosisDTO(
            id=diagnosis.id,
            icd_code=diagnosis.icd_code,
            terms=terms,
        )