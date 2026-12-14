"""Database connection. Works with SQLite or PostgreSQL."""
from collections.abc import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session

from app.core.config import get_settings

url = get_settings().database_url
# SQLite needs this because FastAPI uses several threads.
args = {"check_same_thread": False} if url.startswith("sqlite") else {}
engine = create_engine(url, connect_args=args)


class Base(DeclarativeBase):
    pass


def get_db() -> Iterator[Session]:
    """One session per request, always closed afterwards."""
    with Session(engine) as session:
        yield session
