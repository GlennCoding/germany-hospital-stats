"""add file_hash to ingestion_logs

Revision ID: c4bffb61948a
Revises: 0f98256c7574
Create Date: 2026-04-21 10:15:23.136094

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'c4bffb61948a'
down_revision: Union[str, Sequence[str], None] = '0f98256c7574'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("CREATE TYPE ingestionstatus AS ENUM ('PENDING', 'SUCCESS', 'ERROR')")  # ✅
    op.add_column('ingestion_logs', sa.Column('file_hash', sa.String(), nullable=False, server_default=''))
    op.alter_column('ingestion_logs', 'status',
               existing_type=sa.VARCHAR(),
               type_=sa.Enum('PENDING', 'SUCCESS', 'ERROR', name='ingestionstatus'),
               existing_nullable=False,
               postgresql_using="status::ingestionstatus")
    op.create_index('ix_ingestion_logs_file_hash', 'ingestion_logs', ['file_hash'], unique=False)


def downgrade() -> None:
    op.drop_index('ix_ingestion_logs_file_hash', table_name='ingestion_logs')
    op.alter_column('ingestion_logs', 'status',
               existing_type=sa.Enum('PENDING', 'SUCCESS', 'ERROR', name='ingestionstatus'),
               type_=sa.VARCHAR(),
               existing_nullable=False)
    op.execute("DROP TYPE ingestionstatus")  # ✅
    op.drop_column('ingestion_logs', 'file_hash')
