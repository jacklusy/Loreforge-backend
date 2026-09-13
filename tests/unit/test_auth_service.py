"""Unit tests for AuthService. Repositories are mocked — no real DB involved."""
from unittest.mock import MagicMock

import pytest

from app.core.security import hash_password
from app.exceptions import InvalidCredentialsError
from app.models.user import User
from app.services.auth_service import AuthService


def make_user(email: str = "a@b.com", password: str = "correct-password") -> User:
    return User(id=1, email=email, hashed_password=hash_password(password))


def test_login_returns_token_and_records_success_on_correct_credentials() -> None:
    user_repo = MagicMock()
    user_repo.get_by_email.return_value = make_user(password="correct-password")
    audit_log_repo = MagicMock()

    service = AuthService(user_repo, audit_log_repo)
    token = service.login(email="a@b.com", password="correct-password", ip_address="1.2.3.4")

    assert isinstance(token, str) and token
    audit_log_repo.record.assert_called_once_with(
        event_type="login_success", user_id=1, ip_address="1.2.3.4"
    )


def test_login_raises_and_records_failure_on_wrong_password() -> None:
    user_repo = MagicMock()
    user_repo.get_by_email.return_value = make_user(password="correct-password")
    audit_log_repo = MagicMock()

    service = AuthService(user_repo, audit_log_repo)

    with pytest.raises(InvalidCredentialsError):
        service.login(email="a@b.com", password="wrong-password")

    assert audit_log_repo.record.call_args.kwargs["event_type"] == "login_failed"


def test_login_raises_and_records_failure_on_unknown_email() -> None:
    user_repo = MagicMock()
    user_repo.get_by_email.return_value = None
    audit_log_repo = MagicMock()

    service = AuthService(user_repo, audit_log_repo)

    with pytest.raises(InvalidCredentialsError):
        service.login(email="nobody@example.com", password="whatever")

    assert audit_log_repo.record.call_args.kwargs["event_type"] == "login_failed"
