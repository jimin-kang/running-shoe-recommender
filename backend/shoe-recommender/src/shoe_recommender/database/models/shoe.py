from sqlalchemy import JSON, Computed, Float, ForeignKey, Integer, String
from sqlalchemy import Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from enum import Enum

from shoe_recommender.database.models.base import Base

class CushionLevel(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"

class Responsiveness(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"

class Plate(Enum):
    CARBON = "carbon"
    NYLON = "nylon"
    NONE = "none"

class UseCase(Enum):
    DAILY = "daily"
    TEMPO = "tempo"
    LONG = "long"
    RACE = "race"


class Shoe(Base):
    __tablename__ = "shoes"

    id: Mapped[int] = mapped_column(primary_key=True)

    brand_id: Mapped[int] = mapped_column(
        ForeignKey("brands.id"),
        nullable=False,
    )

    model: Mapped[str] = mapped_column(String(100), nullable=False)
    version: Mapped[int | None] = mapped_column(String(100)) # could be integer, but string for weird version names

    # Physical characteristics
    weight_g: Mapped[float] = mapped_column(Float)
    heel_stack_mm: Mapped[float] = mapped_column(Float)
    forefoot_stack_mm: Mapped[float] = mapped_column(Float)
    drop_mm: Mapped[float] = mapped_column(Float, Computed("heel_stack_mm - forefoot_stack_mm"))

    # Basic categorization
    plate: Mapped[Plate | None] = mapped_column(default=Plate.NONE)
    cushion: Mapped[CushionLevel | None] = mapped_column(
        #  SAEnum(
        #     CushionLevel,
        #     values_callable=lambda enum_cls: [
        #         member.value for member in enum_cls
        #     ],
        # )
    )
    responsiveness: Mapped[Responsiveness | None] = mapped_column()
    use_case: Mapped[UseCase | None] = mapped_column() # TODO: potentially store multiple use cases per shoe (ex: tempo & racing)
    terrain: Mapped[str | None] = mapped_column(String(50))    

    brand: Mapped["Brand"] = relationship(
        back_populates="shoes"
    )