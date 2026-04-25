from shared.database import Base
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import ForeignKey, UniqueConstraint

class Department_Diagnosis_Year(Base):
    __tablename__ = "department_diagnosis_years"

    id: Mapped[int] = mapped_column(primary_key=True)
    department_year_id: Mapped[int] = mapped_column(ForeignKey("department_years.id"))
    diagnosis_id: Mapped[int] = mapped_column(ForeignKey("diagnoses.id"))
    case_amount: Mapped[int] = mapped_column(nullable=True) # sometimes null because of privacy reasons

    __table_args__ = (
        UniqueConstraint("department_year_id", "diagnosis_id", name="uq_dept_year_diag"),
    )
