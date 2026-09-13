"""Business logic for browsing products."""
from app.exceptions import NotFoundError
from app.models.product import Location, Product
from app.repositories.product_repository import DEFAULT_SORT, SORT_EXPRESSIONS, ProductRepository

DEFAULT_PAGE = 1
DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 100
SORT_OPTIONS = tuple(SORT_EXPRESSIONS)


class ProductService:
    """Validates pagination/filter input and coordinates the product repository."""

    def __init__(self, product_repository: ProductRepository) -> None:
        self._product_repository = product_repository

    def list_products(
        self,
        *,
        page: int = DEFAULT_PAGE,
        page_size: int = DEFAULT_PAGE_SIZE,
        location: Location | None = None,
        search: str | None = None,
        sort: str = DEFAULT_SORT,
    ) -> tuple[list[Product], int, int, int]:
        """Return (items, page, page_size, total) for one validated page of products.

        An unrecognised `sort` falls back to the default ordering rather than
        erroring — the value only affects presentation order, so a stale or
        hand-edited query string shouldn't fail the whole request.
        """
        page = max(page, 1)
        page_size = min(max(page_size, 1), MAX_PAGE_SIZE)
        if sort not in SORT_EXPRESSIONS:
            sort = DEFAULT_SORT

        items, total = self._product_repository.list_paginated(
            page=page, page_size=page_size, location=location, search=search, sort=sort
        )
        return items, page, page_size, total

    def get_product(self, product_id: int) -> Product:
        """Return one product by id.

        Raises:
            NotFoundError: if no product with this id exists.
        """
        product = self._product_repository.get_by_id(product_id)
        if product is None:
            raise NotFoundError(f"Product {product_id} not found")
        return product
