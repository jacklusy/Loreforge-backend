"""Shared FastAPI dependencies: DB session access and current-user authentication."""
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import decode_access_token
from app.exceptions import InvalidCredentialsError
from app.models.user import User
from app.repositories.user_repository import UserRepository

# auto_error=False so a missing token is handled below and always maps to our own
# InvalidCredentialsError (-> 401), instead of FastAPI's default 403 for "no
# credentials supplied".
_bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    """Resolve the authenticated user from the request's Bearer token.

    Raises:
        InvalidCredentialsError: if the token is missing, invalid, expired, or no
            longer matches a real user.
    """
    if credentials is None:
        raise InvalidCredentialsError("Missing authentication token")

    user_id = decode_access_token(credentials.credentials)
    if user_id is None:
        raise InvalidCredentialsError("Invalid or expired token")

    user = UserRepository(db).get_by_id(int(user_id))
    if user is None:
        raise InvalidCredentialsError("Invalid or expired token")

    return user
