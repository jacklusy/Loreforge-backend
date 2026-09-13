"""Unit tests for ProductService. The repository is mocked — no real DB involved."""
from unittest.mock import MagicMock

import pytest

from app.exceptions import NotFoundError
from app.models.product import Location, Product
from app.services.product_service import ProductService


def make_product(product_id: int = 1, location: Location = Location.JO) -> Product:
    return Product(
        id=product_id, title="Test Item", description="desc", price=10, location=location
    )


def test_list_products_clamps_page_size_above_max() -> None:
    repo = MagicMock()
    repo.list_paginated.return_value = ([], 0)
    service = ProductService(repo)

    service.list_products(page=1, page_size=500)

    _, kwargs = repo.list_paginated.call_args
    assert kwargs["page_size"] == 100


def test_list_products_clamps_page_below_one() -> None:
    repo = MagicMock()
    repo.list_paginated.return_value = ([], 0)
    service = ProductService(repo)

    _, page, _, _ = service.list_products(page=0, page_size=10)

    assert page == 1


def test_list_products_passes_location_filter_through() -> None:
    repo = MagicMock()
    repo.list_paginated.return_value = ([], 0)
    service = ProductService(repo)

    service.list_products(location=Location.SA)

    _, kwargs = repo.list_paginated.call_args
    assert kwargs["location"] == Location.SA


def test_get_product_returns_product_when_found() -> None:
    repo = MagicMock()
    repo.get_by_id.return_value = make_product(product_id=5)
    service = ProductService(repo)

    product = service.get_product(5)

    assert product.id == 5


def test_get_product_raises_not_found_when_missing() -> None:
    repo = MagicMock()
    repo.get_by_id.return_value = None
    service = ProductService(repo)

    with pytest.raises(NotFoundError):
        service.get_product(999)
