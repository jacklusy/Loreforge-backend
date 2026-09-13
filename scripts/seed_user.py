"""
Create (or update the password of) a demo user for manual testing/grading.

Usage (from the backend/ directory, with the venv active):
    python -m scripts.seed_user <email> <password>
"""
import sys

from app.core.database import SessionLocal
from app.core.security import hash_password
from app.repositories.user_repository import UserRepository


def seed_user(email: str, password: str) -> None:
    """Create the user if it doesn't exist yet, otherwise reset its password."""
    with SessionLocal() as db:
        repo = UserRepository(db)
        user = repo.get_by_email(email)
        if user is None:
            repo.create(email=email, hashed_password=hash_password(password))
            print(f"Created user {email}")
        else:
            user.hashed_password = hash_password(password)
            db.commit()
            print(f"Updated password for {email}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python -m scripts.seed_user <email> <password>")
        sys.exit(1)
    seed_user(sys.argv[1], sys.argv[2])
