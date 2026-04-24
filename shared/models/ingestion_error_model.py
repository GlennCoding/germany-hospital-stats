from shared.database import Base
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import DateTime, ForeignKey
from datetime import datetime, timezone



def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class IngestionError(Base):
    __tablename__ = "ingestion_errors"

    id: Mapped[int] = mapped_column(primary_key=True)
    ingestion_log_id: Mapped[int] = mapped_column(ForeignKey("ingestion_logs.id"))
    error_message: Mapped[str] = mapped_column()
    occurred_at: Mapped[DateTime] = mapped_column(DateTime(timezone=True), default=utcnow)
