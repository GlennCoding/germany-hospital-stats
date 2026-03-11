from shared.database import Base
from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from datetime import datetime


class Department_Year(Base):
    __tablename__ = "department_years"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    department_id : Mapped[int] = mapped_column(ForeignKey("departments.id"))
    year: Mapped[datetime] = mapped_column(unique=True)

    ### random funfacts 