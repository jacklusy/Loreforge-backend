"""Integration tests for the product listing and detail endpoints."""
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models.product import Location, Product


def seed_products(db_session: Session, count: int = 25) -> None:
    """Insert `count` simple products, alternating location."""
    for i in range(1, count + 1):
        db_session.add(
            Product(
                id=i,
                title=f"Item {i}",
                description="desc",
                price=10 + i,
                location=Location.JO if i % 2 else Location.SA,
            )
        )
    db_session.commit()


def test_list_products_default_pagination(
    client: TestClient, auth_headers: dict, db_session: Session
) -> None:
    seed_products(db_session, count=25)

    response = client.get("/products", headers=auth_headers)

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 25
    assert body["page"] == 1
    assert body["page_size"] == 20
    assert len(body["items"]) == 20


def test_list_products_second_page(
    client: TestClient, auth_headers: dict, db_session: Session
) -> None:
    seed_products(db_session, count=25)

    response = client.get("/products?page=2&page_size=20", headers=auth_headers)

    assert response.status_code == 200
    assert len(response.json()["items"]) == 5


def test_list_products_filters_by_location(
    client: TestClient, auth_headers: dict, db_session: Session
) -> None:
    seed_products(db_session, count=10)

    response = client.get("/products?location=JO", headers=auth_headers)

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 5
    assert all(item["location"] == "JO" for item in body["items"])


def test_get_product_returns_details(
    client: TestClient, auth_headers: dict, db_session: Session
) -> None:
    seed_products(db_session, count=1)

    response = client.get("/products/1", headers=auth_headers)

    assert response.status_code == 200
    assert response.json()["id"] == 1


def test_get_product_returns_404_for_unknown_id(
    client: TestClient, auth_headers: dict
) -> None:
    response = client.get("/products/999", headers=auth_headers)

    assert response.status_code == 404


def test_list_products_search_matches_title_case_insensitively(
    client: TestClient, auth_headers: dict, db_session: Session
) -> None:
    db_session.add_all(
        [
            Product(id=1, title="Sword of Valor", description="a blade", price=150, location=Location.JO),
            Product(id=2, title="Potion of Healing", description="restores hp", price=20, location=Location.SA),
        ]
    )
    db_session.commit()

    response = client.get("/products?search=sword", headers=auth_headers)

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 1
    assert body["items"][0]["title"] == "Sword of Valor"


def test_list_products_search_also_matches_description(
    client: TestClient, auth_headers: dict, db_session: Session
) -> None:
    db_session.add_all(
        [
            Product(id=1, title="Sword of Valor", description="a blade", price=150, location=Location.JO),
            Product(id=2, title="Potion of Healing", description="restores hp", price=20, location=Location.SA),
        ]
    )
    db_session.commit()

    response = client.get("/products?search=restores", headers=auth_headers)

    assert response.status_code == 200
    assert response.json()["items"][0]["title"] == "Potion of Healing"


def test_list_products_sorts_by_price(
    client: TestClient, auth_headers: dict, db_session: Session
) -> None:
    seed_products(db_session, count=5)

    ascending = client.get("/products?sort=price_asc", headers=auth_headers).json()["items"]
    descending = client.get("/products?sort=price_desc", headers=auth_headers).json()["items"]

    assert [item["price"] for item in ascending] == sorted(item["price"] for item in ascending)
    assert descending[0]["price"] > descending[-1]["price"]


def test_list_products_ignores_an_unknown_sort_value(
    client: TestClient, auth_headers: dict, db_session: Session
) -> None:
    # Presentation-only input: a stale query string shouldn't 500 or 422.
    seed_products(db_session, count=3)

    response = client.get("/products?sort=nonsense", headers=auth_headers)

    assert response.status_code == 200
    assert response.json()["total"] == 3
