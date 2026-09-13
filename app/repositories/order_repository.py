"""Data access for Order records."""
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
