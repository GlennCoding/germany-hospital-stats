from shared.database import Base
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import ForeignKey
from sqlalchemy import ForeignKey
from datetime import datetime


class Department_Procedure_Year(Base):
    __tablename__ = "department_procedure_years"

    id:Mapped[int] = mapped_column(primary_key=True)
    department_id:Mapped[int] = mapped_column(ForeignKey("departments.id"))
    procedure_id:Mapped[int] = mapped_column(ForeignKey("procedures.id"))
    case_count:Mapped[int] = mapped_column() # number of diagnoses
    year:Mapped[datetime] = mapped_column(unique=True)