"""Request/response schemas for the purchase flow."""
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict

from app.models.product import Location


class OrderRead(BaseModel):
    """A completed order, returned as the purchase receipt."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    product_id: int
    product_title: str
    price_paid: Decimal
    location: Location
    created_at: datetime


class OrderListResponse(BaseModel):
    """One paginated page of a user's own orders."""

    items: list[OrderRead]
    page: int
    page_size: int
    total: int
