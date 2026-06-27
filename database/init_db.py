"""Initialize database schema."""

from sqlalchemy.exc import SQLAlchemyError

from database.connection import get_engine
from database.models import Base


def init_database() -> tuple[bool, str]:
    try:
        engine = get_engine()
        Base.metadata.create_all(engine)
        return True, "Database tables initialized successfully."
    except SQLAlchemyError as exc:
        return False, f"Failed to initialize database: {exc}"
