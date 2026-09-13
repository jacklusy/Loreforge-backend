"""Data access for Product records — queries only, no business rules."""
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.product import Location, Product


class ProductRepository:
    """Encapsulates every query against the products table."""

    def __init__(self, db: Session) -> None:
        self._db = db

    def get_by_id(self, product_id: int) -> Product | None:
        """Return the product with this id, or None if none exists."""
        return self._db.get(Product, product_id)

    def list_paginated(
        self, *, page: int, page_size: int, location: Location | None = None
    ) -> tuple[list[Product], int]:
        """Return one page of products (ordered by id) plus the total matching count."""
        query = select(Product)
        if location is not None:
            query = query.where(Product.location == location)

        total = self._db.scalar(select(func.count()).select_from(query.subquery())) or 0

        items = (
            self._db.execute(
                query.order_by(Product.id).offset((page - 1) * page_size).limit(page_size)
            )
            .scalars()
            .all()
        )
        return list(items), total
