from shared.database import Base
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import ForeignKey


class DiagnosisTerm(Base):
    __tablename__ = "diagnosis_terms"

    id:Mapped[int] = mapped_column(primary_key=True)
    icd_id:Mapped[int] = mapped_column(ForeignKey("diagnoses.id"))
    term:Mapped[str] = mapped_column()