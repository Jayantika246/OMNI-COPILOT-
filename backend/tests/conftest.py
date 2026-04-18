"""Pytest configuration and fixtures"""
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from unittest.mock import MagicMock, Mock
from app.models.base import Base
from app.models.user import User


@pytest.fixture
def db_session():
    """Create a test database session"""
    # Use in-memory SQLite for tests
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    
    SessionLocal = sessionmaker(bind=engine)
    session = SessionLocal()
    
    yield session
    
    session.close()
    engine.dispose()


@pytest.fixture
def mock_db_session():
    """Create a mock database session for unit tests that bypasses validation"""
    # Create a real in-memory session for tools that validate Session type
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    
    SessionLocal = sessionmaker(bind=engine)
    session = SessionLocal()
    
    # Mock the methods we need
    session.refresh = MagicMock()
    
    yield session
    
    session.close()
    engine.dispose()


@pytest.fixture
def mock_user():
    """Create a mock user for testing"""
    user = User(
        id=1,
        email="test@example.com",
        name="Test User"
    )
    user.integrations = []
    return user
