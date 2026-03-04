from shared.database import Base
from sqlalchemy import  ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

class Department(Base):
    __tablename__ = "departments"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    hospital_id: Mapped[int] = mapped_column(ForeignKey("hospitals.id"))
    name: Mapped[str] = mapped_column()
    classification_number : Mapped[int] = mapped_column(index=True, unique=True)

