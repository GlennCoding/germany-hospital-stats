"""add bundesland to hospital_year

Revision ID: 89fce4ba1c77
Revises: 8e0c6a6ca9d8
Create Date: 2026-04-26 22:10:43.803261

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = '89fce4ba1c77'
down_revision: Union[str, Sequence[str], None] = '8e0c6a6ca9d8'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('hospital_years', sa.Column('state', sa.String(), nullable=True))


def downgrade() -> None:
    op.drop_column('hospital_years', 'state')
