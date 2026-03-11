from shared.database import Base
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import ForeignKey
from sqlalchemy import DateTime, ForeignKey
from datetime import datetime



class Department_Diagnosis_Year(Base):
    __tablename__ = "department_diagnosis_years"

    id:Mapped[int] = mapped_column(primary_key=True)
    department_id:Mapped[int] = mapped_column(ForeignKey("departments.id"))
    diagnosis_id:Mapped[int] = mapped_column(ForeignKey("diagnoses.id"))
    case_count:Mapped[int] = mapped_column() # number of diagnoses
    year:Mapped[datetime] = mapped_column(unique=True)