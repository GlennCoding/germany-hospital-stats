from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import Optional

from shared.models.diagnosis_model import Diagnosis
from shared.models.diagnosis_term_model import DiagnosisTerm


class DiagnosisRepository:

    def __init__(self, db: AsyncSession):
        self.db = db

    async def search(self, pattern: str, limit: int) -> list:
        """Search by icd_code or term — for autocomplete."""
        result = await self.db.execute(
            select(
                Diagnosis.icd_code,
                DiagnosisTerm.term,
            )
            .join(DiagnosisTerm, DiagnosisTerm.icd_id == Diagnosis.id)
            .where(
                Diagnosis.icd_code.ilike(pattern)
                | DiagnosisTerm.term.ilike(pattern)
            )
            .order_by(Diagnosis.icd_code)
            .limit(limit)
        )
        return result.all()

    async def get_by_icd_code(self, icd_code: str) -> tuple | None:
        """Get a single diagnosis with all its terms."""
        result = await self.db.execute(
            select(Diagnosis, DiagnosisTerm.term)
            .outerjoin(DiagnosisTerm, DiagnosisTerm.icd_id == Diagnosis.id)
            .where(Diagnosis.icd_code == icd_code)
        )
        return result.all()