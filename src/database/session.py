"""Database session management with auto-detecting engine and SQLite fallback."""
from typing import Generator
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool
from src.config.settings import settings
from src.config.logging_config import logger
from src.database.base import Base

# Import all models so metadata knows about them
import src.database.models  # noqa: F401


def get_engine():
    """Create SQLAlchemy engine with automatic PostgreSQL-to-SQLite fallback."""
    db_url = settings.database_url
    engine = None

    if db_url.startswith("postgresql"):
        try:
            logger.info("Attempting connection to PostgreSQL database at %s", db_url)
            test_engine = create_engine(db_url, pool_pre_ping=True)
            with test_engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            logger.info("Successfully connected to PostgreSQL.")
            engine = test_engine
        except Exception as exc:
            logger.warning(
                "PostgreSQL connection failed (%s). Falling back to local SQLite database: contractguard.db",
                exc,
            )

    if engine is None:
        sqlite_url = "sqlite:///contractguard.db"
        logger.info("Using SQLite database: %s", sqlite_url)
        engine = create_engine(
            sqlite_url,
            connect_args={"check_same_thread": False},
        )

    # Initialize all tables
    Base.metadata.create_all(bind=engine)
    logger.info("Database schemas initialized.")
    return engine


engine = get_engine()
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db() -> Generator[Session, None, None]:
    """Dependency for yielding a transactional database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
