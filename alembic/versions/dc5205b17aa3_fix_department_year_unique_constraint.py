"""fix department_year unique constraint

Revision ID: dc5205b17aa3
Revises: 1bb71a688289
Create Date: 2026-04-19 17:01:07.612756

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'dc5205b17aa3'
down_revision: Union[str, Sequence[str], None] = '1bb71a688289'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.drop_constraint('department_years_year_key', 'department_years', type_='unique')
    op.create_unique_constraint('uq_dept_year', 'department_years', ['department_id', 'year'])

def downgrade() -> None:
    op.drop_constraint('uq_dept_year', 'department_years', type_='unique')
    op.create_unique_constraint('department_years_year_key', 'department_years', ['year'])

