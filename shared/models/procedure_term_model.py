from shared.database import Base
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import ForeignKey, UniqueConstraint


class ProcedureTerm(Base):
    __tablename__ = "procedure_terms"
    __table_args__ = (
        UniqueConstraint("procedure_id", "term", name="uq_procedure_id_term"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    procedure_id: Mapped[int] = mapped_column(ForeignKey("procedures.id"))
    term: Mapped[str] = mapped_column()
