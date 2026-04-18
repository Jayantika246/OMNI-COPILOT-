"""
Property-based tests for User model

Feature: omni-copilot, Property 2: User persistence completeness
Feature: omni-copilot, Property 76: User record persistence
"""
from contextlib import contextmanager
from hypothesis import given, strategies as st, settings
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.models.base import Base
from app.models.user import User


@contextmanager
def get_test_db():
    """Context manager for test database session"""
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    SessionLocal = sessionmaker(bind=engine)
    session = SessionLocal()
    
    try:
        yield session
    finally:
        session.close()
        engine.dispose()


@given(
    email=st.emails(),
    name=st.text(min_size=1, max_size=100).filter(lambda x: x.strip())
)
@settings(max_examples=100)
def test_user_persistence_completeness(email, name):
    """
    **Feature: omni-copilot, Property 2: User persistence completeness**
    **Feature: omni-copilot, Property 76: User record persistence**
    
    For any user creation, the stored user record should contain 
    email, name, and created_at timestamp fields.
    
    Validates: Requirements 1.4, 19.5
    """
    with get_test_db() as db_session:
        # Create user
        user = User(email=email, name=name)
        db_session.add(user)
        db_session.commit()
        db_session.refresh(user)
        
        # Verify all required fields are present and not None
        assert user.id is not None, "User ID should be set after persistence"
        assert user.email == email, "Email should match input"
        assert user.name == name, "Name should match input"
        assert user.created_at is not None, "created_at timestamp should be set"
        
        # Verify user can be retrieved from database
        retrieved_user = db_session.query(User).filter(User.id == user.id).first()
        assert retrieved_user is not None, "User should be retrievable from database"
        assert retrieved_user.email == email, "Retrieved email should match"
        assert retrieved_user.name == name, "Retrieved name should match"
        assert retrieved_user.created_at is not None, "Retrieved created_at should exist"
