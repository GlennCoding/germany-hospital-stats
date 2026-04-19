from shared.database import Base
from sqlalchemy import  ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

class Department(Base):
    __tablename__ = "departments"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    hospital_id: Mapped[int] = mapped_column(ForeignKey("hospitals.id"))
    classification_number : Mapped[int] = mapped_column(index=True)


    __table_args__ = (
        UniqueConstraint("hospital_id", "classification_number", name="uq_dept_hospital_classnum"),
    )