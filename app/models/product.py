"""Product ORM model."""
import enum
from decimal import Decimal

from sqlalchemy import Enum, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Location(str, enum.Enum):
    """Region a product is sold in."""

    JO = "JO"
    SA = "SA"


class Product(Base):
    """A digital game item available for purchase."""

    __tablename__ = "products"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(String(1000), nullable=False)
    price: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    location: Mapped[Location] = mapped_column(Enum(Location, name="location"), nullable=False)
