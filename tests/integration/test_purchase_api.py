"""Integration tests for the purchase (buy) endpoint."""
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.order import Order
from app.models.product import Location, Product


def test_buy_product_creates_order_and_returns_receipt(
    client: TestClient, auth_headers: dict, db_session: Session
) -> None:
    db_session.add(
        Product(id=1, title="Sword", description="A blade", price=150, location=Location.JO)
    )
    db_session.commit()

    response = client.post("/products/1/buy", headers=auth_headers)

    assert response.status_code == 201
    body = response.json()
    assert body["product_id"] == 1
    assert body["product_title"] == "Sword"
    assert float(body["price_paid"]) == 150
    assert body["location"] == "JO"

    orders = db_session.scalars(select(Order)).all()
    assert len(orders) == 1
    assert orders[0].product_title == "Sword"


def test_buy_product_returns_404_for_unknown_product(
    client: TestClient, auth_headers: dict
) -> None:
    response = client.post("/products/999/buy", headers=auth_headers)

    assert response.status_code == 404


def test_buy_product_requires_authentication(client: TestClient) -> None:
    response = client.post("/products/1/buy")

    assert response.status_code == 401
