"""Business logic for the purchase flow."""
from app.exceptions import NotFoundError
from app.models.order import Order
from app.repositories.order_repository import OrderRepository
from app.repositories.product_repository import ProductRepository


class PurchaseService:
    """Buys exactly one product and records the resulting order."""

    def __init__(
        self, product_repository: ProductRepository, order_repository: OrderRepository
    ) -> None:
        self._product_repository = product_repository
        self._order_repository = order_repository

    def buy_product(self, *, user_id: int, product_id: int) -> Order:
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
        return self._order_repository.create(order)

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
