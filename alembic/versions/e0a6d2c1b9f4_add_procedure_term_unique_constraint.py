"""add procedure_terms unique constraint

Revision ID: e0a6d2c1b9f4
Revises: 41ad1a13dbe1
Create Date: 2026-04-26 17:20:00.000000

"""
from typing import Sequence, Union

from alembic import op


# revision identifiers, used by Alembic.
revision: str = "e0a6d2c1b9f4"
down_revision: Union[str, Sequence[str], None] = "41ad1a13dbe1"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        """
        DELETE FROM procedure_terms a
        USING procedure_terms b
        WHERE a.id > b.id
          AND a.procedure_id = b.procedure_id
          AND a.term = b.term
        """
    )
    op.create_unique_constraint(
        "uq_procedure_id_term",
        "procedure_terms",
        ["procedure_id", "term"],
    )


def downgrade() -> None:
    op.drop_constraint("uq_procedure_id_term", "procedure_terms", type_="unique")
