from shared.database import Base
from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from sqlalchemy import UniqueConstraint

class Hospital_Year(Base):
    __tablename__ = "hospital_years"
    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    hospital_id: Mapped[int] = mapped_column(ForeignKey("hospitals.id"), index=True)
    name: Mapped[str] = mapped_column()
    year: Mapped[int] = mapped_column()
    street: Mapped[str] = mapped_column()
    house_number: Mapped[str] = mapped_column()
    postal_code: Mapped[str] = mapped_column()
    town: Mapped[str] = mapped_column()
    phone_number: Mapped[str] = mapped_column()
    website_url: Mapped[str] = mapped_column()
    email: Mapped[str] = mapped_column()
    carrier_type: Mapped[str] = mapped_column(nullable=True)
    is_psychiatric: Mapped[bool] = mapped_column(default=False)
    bed_count: Mapped[int] = mapped_column(default=0)
    inpatient_cases: Mapped[int] = mapped_column(default=0)
    partial_inpatient_cases: Mapped[int] = mapped_column(default=0)
    outpatient_cases: Mapped[int] = mapped_column(default=0)

    __table_args__ = (
        UniqueConstraint("hospital_id", "year", name="uq_hospital_year"),
    )



    ## random funfacts
    # Anzahl_Betten
    # Vollstationaere_Fallzahl
    # Teilstationaere_Fallzahl
    # Ambulante_Fallzahl
    # StaeB_Fallzahl
    # => hiermit dann ggf predicten wieviele Fallzahlen nächstes Jahr (cooles regression modell als addon)

    # Apparative_Ausstattung