from shared.database import Base
from sqlalchemy.orm import Mapped, mapped_column


class Diagnosis(Base): # Diagnose
    __tablename__ = "diagnoses"

    id:Mapped[int] = mapped_column(primary_key=True)
    icd_code:Mapped[int] = mapped_column(unique=True)