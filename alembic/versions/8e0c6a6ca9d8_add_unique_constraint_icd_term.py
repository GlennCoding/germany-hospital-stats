"""add unique constraint icd_term

Revision ID: 8e0c6a6ca9d8
Revises: f0dd0610a027
Create Date: 2026-04-26 20:22:09.870800

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "8e0c6a6ca9d8"
down_revision: Union[str, Sequence[str], None] = "f0dd0610a027"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade():
    op.create_unique_constraint("uq_icd_term", "diagnosis_terms", ["icd_id", "term"])


def downgrade():
    op.drop_constraint("uq_icd_term", "diagnosis_terms")
