"""SQLAlchemy DeclarativeBase declaration."""
from datetime import datetime
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import DateTime


class Base(DeclarativeBase):
    """Base class for all ORM models."""
    pass
