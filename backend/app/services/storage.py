"""Save files on this computer. An S3 version will replace this later."""
from pathlib import Path
from uuid import uuid4

from app.core.config import get_settings


def path_for(key: str) -> Path:
    return Path(get_settings().storage_dir) / key


def save(data: bytes) -> str:
    """Save under a random name (never the user's filename)."""
    key = f"{uuid4().hex}.jpg"
    path = path_for(key)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return key


def delete(key: str) -> None:
    path_for(key).unlink(missing_ok=True)
