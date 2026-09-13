"""Business logic for a user managing their own account."""
from app.core.security import hash_password, verify_password
from app.exceptions import InvalidInputError
from app.repositories.audit_log_repository import AuditLogRepository
from app.repositories.user_repository import UserRepository


class ProfileService:
    """Lets a user change their own password."""

    def __init__(
        self, user_repository: UserRepository, audit_log_repository: AuditLogRepository
    ) -> None:
        self._user_repository = user_repository
        self._audit_log_repository = audit_log_repository

    def change_password(self, *, user_id: int, current_password: str, new_password: str) -> None:
        """Change a user's password after verifying their current one.

        Raises:
            InvalidInputError: if the current password given doesn't match. Not
                InvalidCredentialsError — this user is already authenticated; a
                wrong confirmation here is a validation failure, not a sign their
                session is invalid, and must not trigger the frontend's
                session-expired auto-logout.
        """
        user = self._user_repository.get_by_id(user_id)
        if user is None or not verify_password(current_password, user.hashed_password):
            raise InvalidInputError("Current password is incorrect")

        self._user_repository.update_password(user, hash_password(new_password))
        self._audit_log_repository.record(event_type="password_changed", user_id=user_id)
