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
