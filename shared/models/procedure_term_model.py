from shared.database import Base
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import ForeignKey


class ProcedureTerm(Base):
    __tablename__ = "procedure_terms"

    id:Mapped[int] = mapped_column(primary_key=True)
    procedure_id:Mapped[int] = mapped_column(ForeignKey("procedures.id"))
    term:Mapped[str] = mapped_column()