from shared.database import Base
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import DateTime, Enum
from datetime import datetime, timezone
import enum
from sqlalchemy import Index



def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class IngestionStatus(enum.Enum):
    PENDING = "PENDING"
    SUCCESS = "SUCCESS"
    ERROR = "ERROR"
    SKIPPED = "SKIPPED"

class IngestionLog(Base):
    __tablename__ = "ingestion_logs"

    id: Mapped[int] = mapped_column(primary_key=True)
    file_name: Mapped[str] = mapped_column()
    ik_number: Mapped[str] = mapped_column()
    year: Mapped[int] = mapped_column()
    file_hash: Mapped[str] = mapped_column()
    status: Mapped[IngestionStatus] = mapped_column(Enum(IngestionStatus))
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    finished_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    duration_seconds: Mapped[float] = mapped_column()
    departments_count: Mapped[int] = mapped_column()
    diagnoses_count: Mapped[int] = mapped_column()
    procedures_count: Mapped[int] = mapped_column()


    __table_args__ = (
        Index("ix_ingestion_logs_file_hash", "file_hash"),
    )