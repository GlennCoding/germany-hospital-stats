from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional

from shared.models.procedure_model import Procedure
from shared.models.procedure_term_model import ProcedureTerm


class ProcedureRepository:

    def __init__(self, db: AsyncSession):
        self.db = db

    async def search(self, pattern: str, limit: int) -> list:
        """Search by ops_code or term — for autocomplete."""
        result = await self.db.execute(
            select(
                Procedure.ops_code,
                ProcedureTerm.term,
            )
            .join(ProcedureTerm, ProcedureTerm.procedure_id == Procedure.id)
            .where(
                Procedure.ops_code.ilike(pattern)
                | ProcedureTerm.term.ilike(pattern)
            )
            .order_by(Procedure.ops_code)
            .limit(limit)
        )
        return result.all()

    async def get_by_ops_code(self, ops_code: str) -> list:
        """Get a single procedure with all its terms."""
        result = await self.db.execute(
            select(Procedure, ProcedureTerm.term)
            .outerjoin(ProcedureTerm, ProcedureTerm.procedure_id == Procedure.id)
            .where(Procedure.ops_code == ops_code)
        )
        return result.all()