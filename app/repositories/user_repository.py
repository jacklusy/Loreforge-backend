"""Data access for User records — queries only, no business rules."""
from sqlalchemy.orm import Session

from app.models.user import User


class UserRepository:
    """Encapsulates every query and write against the users table."""

    def __init__(self, db: Session) -> None:
        self._db = db

    def get_by_email(self, email: str) -> User | None:
        """Return the user with this email, or None if none exists."""
        return self._db.query(User).filter(User.email == email).first()

    def get_by_id(self, user_id: int) -> User | None:
        """Return the user with this id, or None if none exists."""
        return self._db.get(User, user_id)

    def create(self, *, email: str, hashed_password: str) -> User:
        """Create and persist a new user."""
        user = User(email=email, hashed_password=hashed_password)
        self._db.add(user)
        self._db.commit()
        self._db.refresh(user)
        return user

    def update_password(self, user: User, hashed_password: str) -> User:
        """Update a user's stored password hash."""
        user.hashed_password = hashed_password
        self._db.commit()
        self._db.refresh(user)
        return user
