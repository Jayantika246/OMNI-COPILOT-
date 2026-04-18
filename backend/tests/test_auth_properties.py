"""
Property-based tests for authentication functionality.
Tests JWT creation, validation, and API security properties.
"""
import pytest
from hypothesis import given, strategies as st, settings
from app.services.auth_service import AuthService
from app.models.user import User
from app.database import SessionLocal
from jose import jwt


# Strategy for generating valid user IDs
user_ids = st.integers(min_value=1, max_value=1000000)


@given(user_id=user_ids)
@settings(max_examples=100)
def test_property_1_jwt_creation_on_successful_oauth(user_id):
    """
    Feature: omni-copilot, Property 1: JWT creation on successful OAuth
    
    For any successful Google OAuth completion, the system should create 
    a valid JWT token containing the user's ID.
    
    Validates: Requirements 1.3
    """
    # Create JWT token
    token = AuthService.create_jwt(user_id)
    
    # Verify token is not empty
    assert token is not None
    assert len(token) > 0
    
    # Verify token can be decoded and contains user_id
    decoded = AuthService.validate_jwt(token)
    assert decoded == user_id


@given(user_id=user_ids)
@settings(max_examples=100)
def test_property_3_jwt_inclusion_in_authenticated_requests(user_id):
    """
    Feature: omni-copilot, Property 3: JWT inclusion in authenticated requests
    
    For any API request from an authenticated session, the request should 
    include the JWT token in the Authorization header.
    
    Validates: Requirements 1.5
    
    Note: This property tests that the JWT token can be created and validated,
    which is the backend's responsibility. The frontend's responsibility to 
    include it in headers is tested separately in frontend tests.
    """
    # Create JWT token (simulating successful authentication)
    token = AuthService.create_jwt(user_id)
    
    # Verify token exists and is valid
    assert token is not None
    assert len(token) > 0
    
    # Verify token can be validated (simulating middleware validation)
    validated_user_id = AuthService.validate_jwt(token)
    assert validated_user_id == user_id



@given(user_id=user_ids)
@settings(max_examples=100)
def test_property_66_jwt_header_inclusion(user_id):
    """
    Feature: omni-copilot, Property 66: JWT header inclusion
    
    For all API requests from the Frontend, the system should include 
    the JWT token in the Authorization header.
    
    Validates: Requirements 17.1
    
    Note: This tests the backend's ability to create tokens that can be 
    included in headers. Frontend inclusion is tested in frontend tests.
    """
    # Create JWT token
    token = AuthService.create_jwt(user_id)
    
    # Verify token is suitable for Authorization header (Bearer token format)
    assert token is not None
    assert isinstance(token, str)
    assert len(token) > 0
    assert "." in token  # JWT format has dots separating parts
    
    # Verify token can be validated (as middleware would do)
    validated_user_id = AuthService.validate_jwt(token)
    assert validated_user_id == user_id


@given(user_id=user_ids)
@settings(max_examples=100)
def test_property_67_jwt_validation_on_requests(user_id):
    """
    Feature: omni-copilot, Property 67: JWT validation on requests
    
    For all API requests received by the Backend, the system should 
    validate the JWT token.
    
    Validates: Requirements 17.2
    """
    # Create a valid JWT token
    token = AuthService.create_jwt(user_id)
    
    # Validate the token (simulating middleware validation)
    validated_user_id = AuthService.validate_jwt(token)
    
    # Verify validation succeeds and returns correct user_id
    assert validated_user_id == user_id


# Strategy for generating invalid tokens
invalid_tokens = st.one_of(
    st.just(""),  # Empty string
    st.just("invalid_token"),  # Invalid format
    st.just("Bearer invalid"),  # Invalid with Bearer prefix
    st.text(min_size=1, max_size=50).filter(lambda x: "." not in x),  # No JWT structure
    st.just("eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.invalid.signature"),  # Malformed JWT
)


@given(invalid_token=invalid_tokens)
@settings(max_examples=100)
def test_property_68_unauthorized_response_on_invalid_token(invalid_token):
    """
    Feature: omni-copilot, Property 68: Unauthorized response on invalid token
    
    For any invalid or missing JWT token, the Backend should return 
    a 401 Unauthorized response.
    
    Validates: Requirements 17.3
    """
    # Attempt to validate invalid token
    with pytest.raises(ValueError):
        AuthService.validate_jwt(invalid_token)


@given(user_id=user_ids)
@settings(max_examples=100)
def test_property_69_user_extraction_on_valid_token(user_id):
    """
    Feature: omni-copilot, Property 69: User extraction on valid token
    
    For any valid JWT token, the Backend should extract the user ID 
    and process the request.
    
    Validates: Requirements 17.4
    """
    # Create valid JWT token
    token = AuthService.create_jwt(user_id)
    
    # Extract user_id from token (simulating middleware)
    extracted_user_id = AuthService.validate_jwt(token)
    
    # Verify correct user_id is extracted
    assert extracted_user_id == user_id
    assert isinstance(extracted_user_id, int)
    assert extracted_user_id > 0
