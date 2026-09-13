"""Integration tests for the current user's own profile endpoints."""
from fastapi.testclient import TestClient

from app.models.user import User


def test_get_my_profile_returns_account_info(
    client: TestClient, auth_headers: dict, test_user: User
) -> None:
    response = client.get("/me", headers=auth_headers)

    assert response.status_code == 200
    body = response.json()
    assert body["email"] == test_user.email
    assert "created_at" in body


def test_get_my_profile_requires_authentication(client: TestClient) -> None:
    response = client.get("/me")

    assert response.status_code == 401


def test_change_password_succeeds_with_correct_current_password(
    client: TestClient, auth_headers: dict
) -> None:
    response = client.put(
        "/me/password",
        headers=auth_headers,
        json={"current_password": "password123", "new_password": "a-new-password"},
    )

    assert response.status_code == 204


def test_change_password_rejects_wrong_current_password_without_401(
    client: TestClient, auth_headers: dict
) -> None:
    # Specifically not 401 — this user is already authenticated, so a wrong
    # confirmation must read as a normal validation error, not a dead session
    # (the frontend force-logs-out on 401 from an authenticated request).
    response = client.put(
        "/me/password",
        headers=auth_headers,
        json={"current_password": "wrong-password", "new_password": "a-new-password"},
    )

    assert response.status_code == 400


def test_change_password_requires_authentication(client: TestClient) -> None:
    response = client.put(
        "/me/password",
        json={"current_password": "password123", "new_password": "a-new-password"},
    )

    assert response.status_code == 401


def test_activity_feed_records_login_and_password_change(
    client: TestClient, auth_headers: dict
) -> None:
    client.put(
        "/me/password",
        headers=auth_headers,
        json={"current_password": "password123", "new_password": "a-new-password"},
    )

    response = client.get("/me/activity", headers=auth_headers)

    assert response.status_code == 200
    event_types = [entry["event_type"] for entry in response.json()]
    assert "login_success" in event_types
    assert "password_changed" in event_types
