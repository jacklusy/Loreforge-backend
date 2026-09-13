"""Integration tests for the authentication endpoint and the auth guard itself."""
from fastapi.testclient import TestClient

from app.models.user import User


def test_login_succeeds_with_correct_credentials(client: TestClient, test_user: User) -> None:
    response = client.post(
        "/auth/login", json={"email": test_user.email, "password": "password123"}
    )

    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"]


def test_login_fails_with_wrong_password(client: TestClient, test_user: User) -> None:
    response = client.post("/auth/login", json={"email": test_user.email, "password": "wrong"})

    assert response.status_code == 401


def test_login_fails_with_unknown_email(client: TestClient) -> None:
    response = client.post(
        "/auth/login", json={"email": "nobody@example.com", "password": "x"}
    )

    assert response.status_code == 401


def test_protected_endpoint_rejects_missing_token(client: TestClient) -> None:
    response = client.get("/products")

    assert response.status_code == 401


def test_protected_endpoint_rejects_invalid_token(client: TestClient) -> None:
    response = client.get("/products", headers={"Authorization": "Bearer garbage"})

    assert response.status_code == 401
