from shared.database import Base
from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from sqlalchemy import UniqueConstraint, Index
from geoalchemy2 import Geography

class Hospital_Year(Base):
    __tablename__ = "hospital_years"
    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    hospital_id: Mapped[int] = mapped_column(ForeignKey("hospitals.id"), index=True)
    name: Mapped[str] = mapped_column()
    year: Mapped[int] = mapped_column(index=True)
    street: Mapped[str] = mapped_column()
    house_number: Mapped[str] = mapped_column()
    postal_code: Mapped[str] = mapped_column()
    town: Mapped[str] = mapped_column()
    phone_number: Mapped[str] = mapped_column()
    website_url: Mapped[str] = mapped_column()
    email: Mapped[str] = mapped_column()
    bed_count: Mapped[int] = mapped_column(default=0)
    inpatient_cases: Mapped[int] = mapped_column(default=0)
    partial_inpatient_cases: Mapped[int] = mapped_column(default=0)
    outpatient_cases: Mapped[int] = mapped_column(default=0)
    state: Mapped[str|None] = mapped_column(index=True, nullable=True)

    latitude: Mapped[float] = mapped_column()
    longitude: Mapped[float] = mapped_column()

    location: Mapped[object | None] = mapped_column(
        Geography(geometry_type="POINT", srid=4326),
        nullable=True,
        index=True
    )


    __table_args__ = (
        UniqueConstraint("hospital_id", "year", name="uq_hospital_year"),
        Index(
            "ix_hospital_years_location_gist",
            "location",
            postgresql_using="gist", # use gist instead of b-tree
        ),
    )
