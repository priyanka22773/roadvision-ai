"""User database operations."""
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import DUMMY_HASH, hasher
from app.models.user import User


def create_user(db: Session, email: str, password: str) -> User | None:
    """Return the new user, or None if the email is taken."""
    user = User(email=email.lower(), password_hash=hasher.hash(password))
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        return None
    db.refresh(user)
    return user


def authenticate(db: Session, email: str, password: str) -> User | None:
    user = db.scalar(select(User).where(User.email == email.lower()))
    valid = hasher.verify(password, user.password_hash if user else DUMMY_HASH)
    return user if user and valid else None
