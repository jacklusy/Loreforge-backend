"""Request/response schemas for product endpoints."""
from decimal import Decimal

from pydantic import BaseModel, ConfigDict

from app.models.product import Location


class ProductRead(BaseModel):
    """A product as returned by the API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str
    price: Decimal
    location: Location


class ProductListResponse(BaseModel):
    """One paginated page of products."""

    items: list[ProductRead]
    page: int
    page_size: int
    total: int
