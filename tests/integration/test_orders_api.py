"""Integration tests for retrieving a past order (e.g. to reload a receipt)."""
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models.product import Location, Product


def test_get_order_returns_the_buyers_own_order(
    client: TestClient, auth_headers: dict, db_session: Session
) -> None:
    db_session.add(
        Product(id=1, title="Sword", description="A blade", price=150, location=Location.JO)
    )
    db_session.commit()
    buy_response = client.post("/products/1/buy", headers=auth_headers)
    order_id = buy_response.json()["id"]

    response = client.get(f"/orders/{order_id}", headers=auth_headers)

    assert response.status_code == 200
    assert response.json()["id"] == order_id


def test_get_order_returns_404_for_unknown_order(
    client: TestClient, auth_headers: dict
) -> None:
    response = client.get("/orders/999", headers=auth_headers)

    assert response.status_code == 404


def test_get_order_requires_authentication(client: TestClient) -> None:
    response = client.get("/orders/1")

    assert response.status_code == 401


def test_list_my_orders_returns_only_my_own_orders(
    client: TestClient, auth_headers: dict, db_session: Session
) -> None:
    db_session.add_all(
        [
            Product(id=1, title="Sword", description="A blade", price=150, location=Location.JO),
            Product(id=2, title="Shield", description="A shield", price=100, location=Location.SA),
        ]
    )
    db_session.commit()
    client.post("/products/1/buy", headers=auth_headers)
    client.post("/products/2/buy", headers=auth_headers)

    response = client.get("/orders", headers=auth_headers)

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 2
    assert len(body["items"]) == 2
    # Newest first.
    assert body["items"][0]["product_title"] == "Shield"


def test_list_my_orders_requires_authentication(client: TestClient) -> None:
    response = client.get("/orders")

    assert response.status_code == 401
