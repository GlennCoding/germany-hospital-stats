from shared.database import Base
from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from datetime import datetime


class Hospital_Year(Base):
    __tablename__ = "hospital_years"
    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    hospital_id : Mapped[int] = mapped_column(ForeignKey("hospitals.id"),index=True)
    name: Mapped[str] = mapped_column()
    year: Mapped[datetime] = mapped_column(unique=True)
    location: Mapped[str] = mapped_column(nullable=True)

    ## random funfacts