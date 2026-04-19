from shared.database import Base
from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column


class Diagnosis(Base):
    __tablename__ = "diagnoses"

    id: Mapped[int] = mapped_column(primary_key=True)
    department_year_id: Mapped[int] = mapped_column(ForeignKey("department_years.id"), index=True)
    icd_code: Mapped[str] = mapped_column() 
    case_amount: Mapped[int] = mapped_column(nullable=True)
