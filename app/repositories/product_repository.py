"""Data access for Product records — queries only, no business rules."""
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.product import Location, Product

# Column expressions for each supported sort, kept here (the query layer) rather
# than letting callers pass raw SQL fragments in.
SORT_EXPRESSIONS = {
    "default": Product.id.asc(),
    "price_asc": Product.price.asc(),
    "price_desc": Product.price.desc(),
    "title_asc": Product.title.asc(),
}
DEFAULT_SORT = "default"


class ProductRepository:
    """Encapsulates every query against the products table."""

    def __init__(self, db: Session) -> None:
        self._db = db

    def get_by_id(self, product_id: int) -> Product | None:
        """Return the product with this id, or None if none exists."""
        return self._db.get(Product, product_id)

    def list_paginated(
        self,
        *,
        page: int,
        page_size: int,
        location: Location | None = None,
        search: str | None = None,
        sort: str = DEFAULT_SORT,
    ) -> tuple[list[Product], int]:
        """Return one page of matching products plus the total matching count."""
        query = select(Product)
        if location is not None:
            query = query.where(Product.location == location)
        if search:
            # ILIKE so the match is case-insensitive; both fields because a user
            # searching "healing" is as likely thinking of the description.
            pattern = f"%{search.strip()}%"
            query = query.where(
                Product.title.ilike(pattern) | Product.description.ilike(pattern)
            )

        total = self._db.scalar(select(func.count()).select_from(query.subquery())) or 0

        order_by = SORT_EXPRESSIONS.get(sort, SORT_EXPRESSIONS[DEFAULT_SORT])
        items = (
            self._db.execute(
                query.order_by(order_by, Product.id)
                .offset((page - 1) * page_size)
                .limit(page_size)
            )
            .scalars()
            .all()
        )
        return list(items), total
