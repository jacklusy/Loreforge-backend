"""Unit tests for ProfileService. Repositories are mocked — no real DB involved."""
from unittest.mock import MagicMock

import pytest

from app.core.security import hash_password, verify_password
from app.exceptions import InvalidInputError
from app.models.user import User
from app.services.profile_service import ProfileService


def make_user(password: str = "old-password") -> User:
    return User(id=1, email="a@b.com", hashed_password=hash_password(password))


def test_change_password_updates_hash_and_records_event() -> None:
    user = make_user(password="old-password")
    user_repo = MagicMock()
    user_repo.get_by_id.return_value = user
    audit_log_repo = MagicMock()

    service = ProfileService(user_repo, audit_log_repo)
    service.change_password(user_id=1, current_password="old-password", new_password="new-password")

    updated_hash = user_repo.update_password.call_args.args[1]
    assert verify_password("new-password", updated_hash)
    audit_log_repo.record.assert_called_once_with(event_type="password_changed", user_id=1)


def test_change_password_raises_invalid_input_not_invalid_credentials_on_wrong_current() -> None:
    # Deliberately not InvalidCredentialsError (401) — this user is already
    # authenticated, so a wrong confirmation must not look like a session error
    # to the frontend and trigger its auto-logout.
    user_repo = MagicMock()
    user_repo.get_by_id.return_value = make_user(password="old-password")
    audit_log_repo = MagicMock()

    service = ProfileService(user_repo, audit_log_repo)

    with pytest.raises(InvalidInputError):
        service.change_password(user_id=1, current_password="wrong", new_password="new-password")

    user_repo.update_password.assert_not_called()
    audit_log_repo.record.assert_not_called()
