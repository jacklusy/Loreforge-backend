"""Data access for Order records."""
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.order import Order


class OrderRepository:
    """Encapsulates every query and write against the orders table."""

    def __init__(self, db: Session) -> None:
        self._db = db

    def create(self, order: Order) -> Order:
        """Persist a new order and return it with its generated id/timestamp."""
        self._db.add(order)
        self._db.commit()
        self._db.refresh(order)
        return order

    def get_by_id(self, order_id: int) -> Order | None:
        """Return the order with this id, or None if none exists."""
        return self._db.get(Order, order_id)

    def list_for_user(
        self, user_id: int, *, page: int, page_size: int
    ) -> tuple[list[Order], int]:
        """Return one page of a user's own orders (newest first) plus the total count."""
        query = select(Order).where(Order.user_id == user_id)
        total = self._db.scalar(select(func.count()).select_from(query.subquery())) or 0

        items = (
            self._db.execute(
                query.order_by(Order.created_at.desc())
                .offset((page - 1) * page_size)
                .limit(page_size)
            )
            .scalars()
            .all()
        )
        return list(items), total
