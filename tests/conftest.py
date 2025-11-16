import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import Base, get_db
from app.main import app

# Import fixtures using pytest_plugins (avoids flake8 star import warnings)
pytest_plugins = [
    "tests.fixtures.user_fixtures",
    "tests.fixtures.transaction_fixtures",
    "tests.fixtures.budget_fixtures",
    "tests.fixtures.ml_fixtures",
    "tests.fixtures.api_fixtures",
    "tests.fixtures.database_fixtures",
]

# Test database URL
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(scope="session")
def db_engine():
    """Create test database engine"""
    Base.metadata.create_all(bind=engine)
    yield engine
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def db_session(db_engine):
    """Create test database session"""
    connection = db_engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)

    yield session

    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture(scope="function")
def client():
    """Create test client"""
    return TestClient(app)


@pytest.fixture
def sample_user_data():
    """Sample user data for testing"""
    return {"email": "test@example.com", "password": "testpassword123"}


@pytest.fixture
def sample_transaction_data():
    """Sample transaction data for testing"""
    return {
        "amount": -25.50,
        "description": "Test transaction",
        "category": "food",
        "type": "expense",
    }


@pytest.fixture
def sample_budget_data():
    """Sample budget data for testing"""
    return {
        "category": "food",
        "amount": "500.00",
        "period": "monthly",
        "is_active": True,
    }
