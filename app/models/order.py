"""Order ORM model — the record of a completed purchase, used to render a receipt."""
from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy import DateTime, Enum, ForeignKey, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.product import Location


class Order(Base):
    """
    A completed purchase of exactly one product.

    Product details (title, price, location) are snapshotted at purchase time so a
    receipt stays accurate even if the underlying product is later changed or removed.
    """

    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id"), nullable=False)

    product_title: Mapped[str] = mapped_column(String(200), nullable=False)
    price_paid: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    location: Mapped[Location] = mapped_column(Enum(Location, name="location"), nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
