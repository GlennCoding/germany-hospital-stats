from shared.database import Base
from sqlalchemy import ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column


class Department_Year(Base):
    __tablename__ = "department_years"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    department_id: Mapped[int] = mapped_column(ForeignKey("departments.id"))
    name: Mapped[str] = mapped_column()
    year: Mapped[int] = mapped_column()
    inpatient_cases: Mapped[int] = mapped_column(default=0)
    partial_inpatient_cases: Mapped[int] = mapped_column(default=0)

    __table_args__ = (
        UniqueConstraint("department_id", "year", name="uq_dept_year"),
    )

