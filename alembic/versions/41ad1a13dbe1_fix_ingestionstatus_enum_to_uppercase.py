"""fix ingestionstatus enum to uppercase

Revision ID: 41ad1a13dbe1
Revises: a0da8fa3a2e2
Create Date: 2026-04-21 11:42:24.041817

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '41ad1a13dbe1'
down_revision: Union[str, Sequence[str], None] = 'a0da8fa3a2e2'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("ALTER TABLE ingestion_logs ALTER COLUMN status TYPE text")
    op.execute("UPDATE ingestion_logs SET status = 'PENDING' WHERE status = 'pending'")
    op.execute("UPDATE ingestion_logs SET status = 'SUCCESS' WHERE status = 'success'")
    op.execute("UPDATE ingestion_logs SET status = 'ERROR' WHERE status = 'error'")
    op.execute("UPDATE ingestion_logs SET status = 'SKIPPED' WHERE status = 'skipped'")
    op.execute("DROP TYPE ingestionstatus")
    op.execute("CREATE TYPE ingestionstatus AS ENUM ('PENDING', 'SUCCESS', 'ERROR', 'SKIPPED')")
    op.execute("ALTER TABLE ingestion_logs ALTER COLUMN status TYPE ingestionstatus USING status::ingestionstatus")

def downgrade() -> None:
    pass

