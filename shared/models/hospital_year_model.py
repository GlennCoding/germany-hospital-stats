from shared.database import Base
from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from sqlalchemy import UniqueConstraint

class Hospital_Year(Base):
    __tablename__ = "hospital_years"
    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    hospital_id: Mapped[int] = mapped_column(ForeignKey("hospitals.id"), index=True)
    name: Mapped[str] = mapped_column()
    year: Mapped[int] = mapped_column()  # unique=True weg
    street: Mapped[str] = mapped_column(nullable=True)
    house_number: Mapped[str] = mapped_column(nullable=True)
    postal_code: Mapped[str] = mapped_column(nullable=True)
    town: Mapped[str] = mapped_column(nullable=True)
    phone_number: Mapped[str] = mapped_column(nullable=True)
    website_url: Mapped[str] = mapped_column(nullable=True)
    email: Mapped[str] = mapped_column(nullable=True)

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