"""Property-based tests for conversation endpoints."""
import pytest
from hypothesis import given, strategies as st, settings, HealthCheck
from fastapi.testclient import TestClient
from unittest.mock import Mock, patch

from app.main import app
from app.models.conversation import Conversation


# Strategies
@st.composite
def valid_conversation_title(draw):
    """Generate valid conversation titles."""
    return draw(st.text(min_size=1, max_size=200, alphabet=st.characters(blacklist_categories=('Cs', 'Cc'))))


class TestConversationEndpointProperties:
    """Property-based tests for conversation endpoints."""
    
    @given(title=valid_conversation_title())
    @settings(max_examples=15, deadline=2000, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_create_conversation_returns_conversation(self, title, mock_db_session, mock_user):
        """Property: Creating conversation returns conversation object."""
        client = TestClient(app)
        
        with patch('app.api.conversations.get_current_user', return_value=mock_user), \
             patch('app.api.conversations.get_db', return_value=mock_db_session):
            
            response = client.post(
                "/api/conversations/",
                json={"title": title},
                headers={"Authorization": "Bearer mock_token"}
            )
            
            assert response.status_code == 200
            data = response.json()
            assert "id" in data
            assert data["title"] == title
            assert "created_at" in data
    
    @settings(max_examples=10, deadline=2000, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_list_conversations_returns_list(self, mock_db_session, mock_user):
        """Property: Listing conversations returns a list."""
        client = TestClient(app)
        
        with patch('app.api.conversations.get_current_user', return_value=mock_user), \
             patch('app.api.conversations.get_db', return_value=mock_db_session):
            mock_db_session.query().filter().order_by().all.return_value = []
            
            response = client.get(
                "/api/conversations/",
                headers={"Authorization": "Bearer mock_token"}
            )
            
            assert response.status_code == 200
            data = response.json()
            assert isinstance(data, list)
    
    @given(conversation_id=st.integers(min_value=1, max_value=1000))
    @settings(max_examples=15, deadline=2000, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_get_conversation_with_valid_id(self, conversation_id, mock_db_session, mock_user):
        """Property: Getting conversation with valid ID returns conversation."""
        client = TestClient(app)
        
        mock_conversation = Conversation(
            id=conversation_id,
            user_id=mock_user.id,
            title="Test Conversation"
        )
        
        with patch('app.api.conversations.get_current_user', return_value=mock_user), \
             patch('app.api.conversations.get_db', return_value=mock_db_session):
            mock_db_session.query().filter().first.return_value = mock_conversation
            
            response = client.get(
                f"/api/conversations/{conversation_id}",
                headers={"Authorization": "Bearer mock_token"}
            )
            
            assert response.status_code == 200
            data = response.json()
            assert data["id"] == conversation_id
    
    @given(conversation_id=st.integers(min_value=1, max_value=1000))
    @settings(max_examples=15, deadline=2000, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_get_nonexistent_conversation_returns_404(self, conversation_id, mock_db_session, mock_user):
        """Property: Getting nonexistent conversation returns 404."""
        client = TestClient(app)
        
        with patch('app.api.conversations.get_current_user', return_value=mock_user), \
             patch('app.api.conversations.get_db', return_value=mock_db_session):
            mock_db_session.query().filter().first.return_value = None
            
            response = client.get(
                f"/api/conversations/{conversation_id}",
                headers={"Authorization": "Bearer mock_token"}
            )
            
            assert response.status_code == 404
    
    @given(conversation_id=st.integers(min_value=1, max_value=1000))
    @settings(max_examples=15, deadline=2000, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_delete_conversation_returns_success(self, conversation_id, mock_db_session, mock_user):
        """Property: Deleting conversation returns success message."""
        client = TestClient(app)
        
        mock_conversation = Conversation(
            id=conversation_id,
            user_id=mock_user.id,
            title="Test Conversation"
        )
        
        with patch('app.api.conversations.get_current_user', return_value=mock_user), \
             patch('app.api.conversations.get_db', return_value=mock_db_session):
            mock_db_session.query().filter().first.return_value = mock_conversation
            
            response = client.delete(
                f"/api/conversations/{conversation_id}",
                headers={"Authorization": "Bearer mock_token"}
            )
            
            assert response.status_code == 200
            data = response.json()
            assert "message" in data
    
    @given(conversation_id=st.integers(min_value=1, max_value=1000))
    @settings(max_examples=15, deadline=2000, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_delete_nonexistent_conversation_returns_404(self, conversation_id, mock_db_session, mock_user):
        """Property: Deleting nonexistent conversation returns 404."""
        client = TestClient(app)
        
        with patch('app.api.conversations.get_current_user', return_value=mock_user), \
             patch('app.api.conversations.get_db', return_value=mock_db_session):
            mock_db_session.query().filter().first.return_value = None
            
            response = client.delete(
                f"/api/conversations/{conversation_id}",
                headers={"Authorization": "Bearer mock_token"}
            )
            
            assert response.status_code == 404
