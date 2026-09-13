"""Business logic for the purchase flow."""
from app.exceptions import NotFoundError
from app.models.order import Order
from app.repositories.audit_log_repository import AuditLogRepository
from app.repositories.order_repository import OrderRepository
from app.repositories.product_repository import ProductRepository

DEFAULT_PAGE = 1
DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 100


class PurchaseService:
    """Buys exactly one product and records/retrieves the resulting orders."""

    def __init__(
        self,
        product_repository: ProductRepository,
        order_repository: OrderRepository,
        audit_log_repository: AuditLogRepository,
    ) -> None:
        self._product_repository = product_repository
        self._order_repository = order_repository
        self._audit_log_repository = audit_log_repository

    def buy_product(
        self, *, user_id: int, product_id: int, ip_address: str | None = None
    ) -> Order:
        """Create an order for one product, snapshotting its details for the receipt.

        Raises:
            NotFoundError: if the product does not exist.
        """
        product = self._product_repository.get_by_id(product_id)
        if product is None:
            raise NotFoundError(f"Product {product_id} not found")

        order = Order(
            user_id=user_id,
            product_id=product.id,
            product_title=product.title,
            price_paid=product.price,
            location=product.location,
        )
        order = self._order_repository.create(order)

        self._audit_log_repository.record(
            event_type="product_purchased",
            user_id=user_id,
            ip_address=ip_address,
            metadata={"order_id": str(order.id), "product_id": str(product_id)},
        )
        return order

    def get_order_for_user(self, *, user_id: int, order_id: int) -> Order:
        """Return one order, but only if it belongs to this user.

        Deliberately raises the same error whether the order doesn't exist or
        belongs to someone else, so this endpoint never reveals that an order id
        belonging to another user exists.

        Raises:
            NotFoundError: if the order doesn't exist or isn't owned by this user.
        """
        order = self._order_repository.get_by_id(order_id)
        if order is None or order.user_id != user_id:
            raise NotFoundError(f"Order {order_id} not found")
        return order

    def list_orders_for_user(
        self, *, user_id: int, page: int = DEFAULT_PAGE, page_size: int = DEFAULT_PAGE_SIZE
    ) -> tuple[list[Order], int, int, int]:
        """Return (items, page, page_size, total) for one page of a user's own orders."""
        page = max(page, 1)
        page_size = min(max(page_size, 1), MAX_PAGE_SIZE)

        items, total = self._order_repository.list_for_user(
            user_id, page=page, page_size=page_size
        )
        return items, page, page_size, total
