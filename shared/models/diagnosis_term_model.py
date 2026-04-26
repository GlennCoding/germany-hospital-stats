from shared.database import Base
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import ForeignKey, UniqueConstraint


class DiagnosisTerm(Base):
    __tablename__ = "diagnosis_terms"
    __table_args__ = (UniqueConstraint("icd_id", "term", name="uq_diagnosis_id_term"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    icd_id: Mapped[int] = mapped_column(ForeignKey("diagnoses.id"))
    term: Mapped[str] = mapped_column()
