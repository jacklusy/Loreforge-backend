"""Business logic for authentication."""
from app.core.security import create_access_token, verify_password
from app.exceptions import InvalidCredentialsError
from app.repositories.audit_log_repository import AuditLogRepository
from app.repositories.user_repository import UserRepository


class AuthService:
    """Verifies credentials, issues access tokens, and records login attempts."""

    def __init__(
        self, user_repository: UserRepository, audit_log_repository: AuditLogRepository
    ) -> None:
        self._user_repository = user_repository
        self._audit_log_repository = audit_log_repository

    def login(self, *, email: str, password: str, ip_address: str | None = None) -> str:
        """Validate credentials, record the attempt, and return a signed JWT.

        Raises:
            InvalidCredentialsError: if the email is unknown or the password is wrong.
        """
        user = self._user_repository.get_by_email(email)
        if user is None or not verify_password(password, user.hashed_password):
            self._audit_log_repository.record(
                event_type="login_failed", ip_address=ip_address, metadata={"email": email}
            )
            raise InvalidCredentialsError("Incorrect email or password")

        self._audit_log_repository.record(
            event_type="login_success", user_id=user.id, ip_address=ip_address
        )
        return create_access_token(subject=str(user.id))
