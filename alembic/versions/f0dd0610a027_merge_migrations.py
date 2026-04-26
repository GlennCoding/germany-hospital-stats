"""merge migrations

Revision ID: f0dd0610a027
Revises: a957373d7382, e0a6d2c1b9f4
Create Date: 2026-04-26 19:45:29.841235

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'f0dd0610a027'
down_revision: Union[str, Sequence[str], None] = ('a957373d7382', 'e0a6d2c1b9f4')
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
