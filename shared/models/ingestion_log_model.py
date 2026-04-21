from shared.database import Base
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import DateTime
from datetime import datetime, timezone



def utcnow() -> datetime:
    return datetime.now(timezone.utc)

class IngestionLog(Base):
    __tablename__ = "ingestion_logs"

    id: Mapped[int] = mapped_column(primary_key=True)
    file_name: Mapped[str] = mapped_column()
    ik_number: Mapped[str] = mapped_column()
    year: Mapped[int] = mapped_column()
    status: Mapped[str] = mapped_column() 
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    finished_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    duration_seconds: Mapped[float] = mapped_column()
    departments_count: Mapped[int] = mapped_column()
    diagnoses_count: Mapped[int] = mapped_column()
    procedures_count: Mapped[int] = mapped_column()
