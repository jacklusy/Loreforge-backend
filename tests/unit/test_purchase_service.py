"""Unit tests for PurchaseService. Repositories are mocked — no real DB involved."""
from unittest.mock import MagicMock

import pytest

from app.exceptions import NotFoundError
from app.models.order import Order
from app.models.product import Location, Product
from app.services.purchase_service import PurchaseService


def test_buy_product_creates_order_with_snapshotted_fields() -> None:
    product_repo = MagicMock()
    product_repo.get_by_id.return_value = Product(
        id=7, title="Mystic Wand", description="desc", price=200, location=Location.SA
    )
    order_repo = MagicMock()
    order_repo.create.side_effect = lambda order: order  # pass-through, as if persisted
    audit_log_repo = MagicMock()

    service = PurchaseService(product_repo, order_repo, audit_log_repo)
    order = service.buy_product(user_id=1, product_id=7)

    assert order.user_id == 1
    assert order.product_id == 7
    assert order.product_title == "Mystic Wand"
    assert order.price_paid == 200
    assert order.location == Location.SA
    order_repo.create.assert_called_once()
    audit_log_repo.record.assert_called_once()
    assert audit_log_repo.record.call_args.kwargs["event_type"] == "product_purchased"


def test_buy_product_raises_not_found_when_product_missing() -> None:
    product_repo = MagicMock()
    product_repo.get_by_id.return_value = None
    order_repo = MagicMock()
    audit_log_repo = MagicMock()

    service = PurchaseService(product_repo, order_repo, audit_log_repo)

    with pytest.raises(NotFoundError):
        service.buy_product(user_id=1, product_id=999)

    order_repo.create.assert_not_called()
    audit_log_repo.record.assert_not_called()


def test_get_order_for_user_returns_order_when_owned() -> None:
    order_repo = MagicMock()
    order_repo.get_by_id.return_value = Order(id=1, user_id=1, product_id=7)

    service = PurchaseService(MagicMock(), order_repo, MagicMock())
    order = service.get_order_for_user(user_id=1, order_id=1)

    assert order.id == 1


def test_get_order_for_user_raises_not_found_when_missing() -> None:
    order_repo = MagicMock()
    order_repo.get_by_id.return_value = None

    service = PurchaseService(MagicMock(), order_repo, MagicMock())

    with pytest.raises(NotFoundError):
        service.get_order_for_user(user_id=1, order_id=999)


def test_get_order_for_user_raises_not_found_when_owned_by_someone_else() -> None:
    order_repo = MagicMock()
    order_repo.get_by_id.return_value = Order(id=1, user_id=2, product_id=7)

    service = PurchaseService(MagicMock(), order_repo, MagicMock())

    with pytest.raises(NotFoundError):
        service.get_order_for_user(user_id=1, order_id=1)


def test_list_orders_for_user_clamps_page_size_above_max() -> None:
    order_repo = MagicMock()
    order_repo.list_for_user.return_value = ([], 0)

    service = PurchaseService(MagicMock(), order_repo, MagicMock())
    service.list_orders_for_user(user_id=1, page=1, page_size=500)

    _, kwargs = order_repo.list_for_user.call_args
    assert kwargs["page_size"] == 100
