"""Business logic for authentication."""
from app.core.security import create_access_token, verify_password
from app.exceptions import InvalidCredentialsError
from app.repositories.user_repository import UserRepository


class AuthService:
    """Verifies credentials and issues access tokens."""

    def __init__(self, user_repository: UserRepository) -> None:
        self._user_repository = user_repository

    def login(self, *, email: str, password: str) -> str:
        """Validate credentials and return a signed JWT access token.

        Raises:
            InvalidCredentialsError: if the email is unknown or the password is wrong.
        """
        user = self._user_repository.get_by_email(email)
        if user is None or not verify_password(password, user.hashed_password):
            raise InvalidCredentialsError("Incorrect email or password")
        return create_access_token(subject=str(user.id))
