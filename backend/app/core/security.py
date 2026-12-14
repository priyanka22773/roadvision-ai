"""Password hashing and login tokens."""
from datetime import datetime, timedelta, timezone

import jwt
from pwdlib import PasswordHash

from app.core.config import get_settings

hasher = PasswordHash.recommended()  # Argon2
# Checked when the email is unknown, so both failures take similar time.
DUMMY_HASH = hasher.hash("not-a-real-password")


def create_token(user_id: int) -> str:
    s = get_settings()
    expires = datetime.now(timezone.utc) + timedelta(minutes=s.token_minutes)
    return jwt.encode({"sub": str(user_id), "exp": expires}, s.jwt_secret, algorithm="HS256")


def read_token(token: str) -> int:
    """Return the user id, or raise if the token is fake or expired."""
    data = jwt.decode(
        token, get_settings().jwt_secret, algorithms=["HS256"],
        options={"require": ["sub", "exp"]},
    )
    return int(data["sub"])
