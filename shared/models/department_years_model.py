from shared.database import Base
from sqlalchemy import DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

class Department_Year(Base):
    __tablename__ = "department_years"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    department_id = Mapped[str] = mapped_column(ForeignKey("departments.id"))
    year: Mapped[DateTime] = mapped_column(unique=True)

    ### random funfacts 