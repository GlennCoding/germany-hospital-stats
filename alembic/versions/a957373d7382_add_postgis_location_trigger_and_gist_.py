"""add postgis location trigger and gist index

Revision ID: a957373d7382
Revises: fb7493004b7a
Create Date: 2026-04-26 11:07:58.445242

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from pathlib import Path
from geoalchemy2 import Geography




# revision identifiers, used by Alembic.
revision: str = 'a957373d7382'
down_revision: Union[str, Sequence[str], None] = 'fb7493004b7a'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _exec_sql_file(relative_path: str) -> None:

    root = Path(op.get_context().config.config_file_name).resolve().parent
    sql_path = (root / relative_path).resolve()
    op.execute(sql_path.read_text(encoding="utf-8"))


def upgrade() -> None:

    _exec_sql_file("shared/sql/add_postgis.sql")


    #  add new column
    op.add_column(
        "hospital_years",
        sa.Column("location", Geography(geometry_type="POINT", srid=4326), nullable=True),
    )

    # add index 
    op.create_index(
        "ix_hospital_years_location_gist",
        "hospital_years",
        ["location"],
        postgresql_using="gist",
    )

    # execute sql commands in given file
    _exec_sql_file("shared/sql/trigger.sql")


def downgrade() -> None:
    op.drop_index("ix_hospital_years_location_gist", table_name="hospital_years")
    op.execute("DROP TRIGGER IF EXISTS trg_hospital_years_set_location ON hospital_years;")
    op.execute("DROP FUNCTION IF EXISTS hospital_years_set_location_from_lat_lng();")
    op.drop_column("hospital_years", "location")
