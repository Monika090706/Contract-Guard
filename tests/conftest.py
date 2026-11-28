"""Test fixtures for ContractGuard AI test suite."""
import os
import tempfile
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from src.database.base import Base
from src.database.session import get_db
from src.api.main import app
from src.database.repositories.user_repo import UserRepository
from src.security.auth import hash_password
from src.security.jwt_handler import create_access_token


@pytest.fixture(scope="session")
def engine():
    """Create in-memory SQLite engine for tests."""
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    return engine


@pytest.fixture(scope="function")
def db_session(engine):
    """Provide a transactional database session per test function."""
    connection = engine.connect()
    transaction = connection.begin()
    session = sessionmaker(bind=connection)()

    # Ensure tables exist
    Base.metadata.create_all(bind=connection)

    yield session

    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture(scope="function")
def client(db_session):
    """FastAPI TestClient with overridden get_db dependency."""
    def _override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = _override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def counsel_user(db_session):
    """Seed test legal counsel user."""
    repo = UserRepository(db_session)
    existing = repo.get_by_email("test_counsel@contractguard.ai")
    if existing:
        return existing
    return repo.create(
        email="test_counsel@contractguard.ai",
        hashed_password=hash_password("TestSecret123!"),
        role="legal_counsel",
    )


@pytest.fixture
def auth_headers(counsel_user):
    """JWT bearer auth header fixture."""
    token = create_access_token(
        data={"sub": str(counsel_user.id), "email": counsel_user.email, "role": counsel_user.role}
    )
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def sample_txt_file():
    """Create a temporary sample contract text file."""
    content = """MASTER SERVICES AGREEMENT
Between Acme Corp and Beta LLC, dated October 15, 2026.
Contact: legal@acme.com, Phone: (555) 123-4567, SSN: 000-11-2222.

SECTION 1. TERM
The term shall be twelve (12) months from the Effective Date.

SECTION 2. INDEMNITY
Client shall fully indemnify and hold harmless Vendor from all third-party claims.

SECTION 3. LIMITATION OF LIABILITY
Neither party's aggregate cumulative liability shall exceed total fees paid in the past 12 months.

SECTION 4. GOVERNING LAW
This agreement is governed by the laws of the State of Delaware.
"""
    with tempfile.NamedTemporaryFile("w+", suffix=".txt", delete=False) as f:
        f.write(content)
        temp_path = f.name
    yield temp_path
    if os.path.exists(temp_path):
        os.remove(temp_path)
