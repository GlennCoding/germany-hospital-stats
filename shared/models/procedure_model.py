from shared.database import Base
from sqlalchemy.orm import Mapped, mapped_column


class Procedure(Base): # Diagnose
    __tablename__ = "procedures"

    id:Mapped[int] = mapped_column(primary_key=True)
    ops_code:Mapped[int] = mapped_column(unique=True)