"""add hospital_year contact columns

Revision ID: 4d2c3a8f6b1a
Revises: 1b8f5c227436
Create Date: 2026-03-13 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "4d2c3a8f6b1a"
down_revision: Union[str, Sequence[str], None] = "1b8f5c227436"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("hospital_years", sa.Column("street", sa.String(), nullable=True))
    op.add_column(
        "hospital_years", sa.Column("house_number", sa.String(), nullable=True)
    )
    op.add_column(
        "hospital_years", sa.Column("postal_code", sa.String(), nullable=True)
    )
    op.add_column("hospital_years", sa.Column("town", sa.String(), nullable=True))
    op.add_column(
        "hospital_years", sa.Column("phone_number", sa.String(), nullable=True)
    )
    op.add_column(
        "hospital_years", sa.Column("website_url", sa.String(), nullable=True)
    )
    op.add_column("hospital_years", sa.Column("email", sa.String(), nullable=True))



def downgrade() -> None:
    op.drop_column("hospital_years", "email")
    op.drop_column("hospital_years", "website_url")
    op.drop_column("hospital_years", "phone_number")
    op.drop_column("hospital_years", "town")
    op.drop_column("hospital_years", "postal_code")
    op.drop_column("hospital_years", "house_number")
    op.drop_column("hospital_years", "street")
