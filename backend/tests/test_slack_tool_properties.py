"""Property-based tests for SlackSearchTool."""
import pytest
from hypothesis import given, strategies as st, assume, settings, HealthCheck
from unittest.mock import Mock, MagicMock, patch
from datetime import datetime
import time

from app.tools.slack_search_tool import SlackSearchTool, SlackSearchInput
from app.models.user import User
from app.models.integration import Integration


# Strategies
@st.composite
def valid_slack_query(draw):
    """Generate valid Slack search queries."""
    query_types = [
        st.text(min_size=1, max_size=100, alphabet=st.characters(blacklist_categories=('Cs', 'Cc'))),
        st.from_regex(r'[a-zA-Z0-9 ]{1,50}', fullmatch=True),
        st.sampled_from(['deployment', 'bug', 'feature', 'meeting', 'update'])
    ]
    return draw(st.one_of(*query_types))


@st.composite
def mock_slack_message(draw):
    """Generate mock Slack message data."""
    timestamp = time.time() - draw(st.integers(min_value=0, max_value=86400 * 30))  # Last 30 days
    
    return {
        'text': draw(st.text(min_size=1, max_size=300)),
        'username': draw(st.text(min_size=1, max_size=50)),
        'channel': {
            'name': draw(st.from_regex(r'[a-z0-9-]{1,30}', fullmatch=True))
        },
        'ts': str(timestamp),
        'permalink': draw(st.from_regex(r'https://[a-z0-9-]+\.slack\.com/archives/[A-Z0-9]+/p[0-9]+', fullmatch=True))
    }


class TestSlackSearchToolProperties:
    """Property-based tests for Slack search tool."""
    
    @given(query=valid_slack_query(), max_results=st.integers(min_value=1, max_value=50))
    @settings(max_examples=20, deadline=2000, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_slack_search_returns_string(self, query, max_results, mock_db_session, mock_user_with_slack):
        """Property: Slack search always returns a string response."""
        tool = SlackSearchTool(user=mock_user_with_slack, db=mock_db_session)
        
        with patch('app.tools.slack_search_tool.requests.get') as mock_get:
            mock_response = MagicMock()
            mock_response.json.return_value = {'ok': True, 'messages': {'matches': []}}
            mock_get.return_value = mock_response
            
            result = tool._run(query=query, max_results=max_results)
            
            assert isinstance(result, str)
            assert len(result) > 0
    
    @given(query=valid_slack_query())
    @settings(max_examples=15, deadline=2000, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_slack_search_without_integration(self, query, mock_db_session, mock_user):
        """Property: Returns error message when Slack not connected."""
        tool = SlackSearchTool(user=mock_user, db=mock_db_session)
        
        result = tool._run(query=query)
        
        assert isinstance(result, str)
        assert "not connected" in result.lower() or "connect" in result.lower()
    
    @given(
        query=valid_slack_query(),
        messages=st.lists(mock_slack_message(), min_size=1, max_size=10)
    )
    @settings(max_examples=15, deadline=2000, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_slack_search_formats_results(self, query, messages, mock_db_session, mock_user_with_slack):
        """Property: Results contain message text and metadata."""
        tool = SlackSearchTool(user=mock_user_with_slack, db=mock_db_session)
        
        with patch('app.tools.slack_search_tool.requests.get') as mock_get:
            mock_response = MagicMock()
            mock_response.json.return_value = {'ok': True, 'messages': {'matches': messages}}
            mock_get.return_value = mock_response
            
            result = tool._run(query=query)
            
            assert isinstance(result, str)
            # Check that usernames appear in results
            for msg in messages[:3]:  # Check first 3 messages
                assert msg['username'] in result or len(msg['username']) > 50
            # Check that channel info is included
            assert 'Time:' in result or 'time' in result.lower()
    
    @given(query=valid_slack_query())
    @settings(max_examples=15, deadline=2000, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_slack_search_handles_no_results(self, query, mock_db_session, mock_user_with_slack):
        """Property: Handles empty results gracefully."""
        tool = SlackSearchTool(user=mock_user_with_slack, db=mock_db_session)
        
        with patch('app.tools.slack_search_tool.requests.get') as mock_get:
            mock_response = MagicMock()
            mock_response.json.return_value = {'ok': True, 'messages': {'matches': []}}
            mock_get.return_value = mock_response
            
            result = tool._run(query=query)
            
            assert isinstance(result, str)
            assert "no messages" in result.lower() or "not found" in result.lower()
    
    @given(query=valid_slack_query())
    @settings(max_examples=15, deadline=2000, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_slack_search_handles_api_errors(self, query, mock_db_session, mock_user_with_slack):
        """Property: Handles API errors gracefully."""
        tool = SlackSearchTool(user=mock_user_with_slack, db=mock_db_session)
        
        with patch('app.tools.slack_search_tool.requests.get') as mock_get:
            mock_response = MagicMock()
            mock_response.json.return_value = {'ok': False, 'error': 'invalid_auth'}
            mock_get.return_value = mock_response
            
            result = tool._run(query=query)
            
            assert isinstance(result, str)
            assert "error" in result.lower()
    
    @given(
        query=valid_slack_query(),
        max_results=st.integers(min_value=1, max_value=50)
    )
    @settings(max_examples=15, deadline=2000, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_slack_search_respects_max_results(self, query, max_results, mock_db_session, mock_user_with_slack):
        """Property: Respects max_results parameter."""
        tool = SlackSearchTool(user=mock_user_with_slack, db=mock_db_session)
        
        with patch('app.tools.slack_search_tool.requests.get') as mock_get:
            mock_response = MagicMock()
            mock_response.json.return_value = {'ok': True, 'messages': {'matches': []}}
            mock_get.return_value = mock_response
            
            tool._run(query=query, max_results=max_results)
            
            # Verify count parameter was set correctly
            call_args = mock_get.call_args
            params = call_args[1]['params']
            assert params['count'] == min(max_results, 100)
    
    @given(query=valid_slack_query())
    @settings(max_examples=15, deadline=2000, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_slack_search_includes_proper_headers(self, query, mock_db_session, mock_user_with_slack):
        """Property: Includes proper Slack API headers."""
        tool = SlackSearchTool(user=mock_user_with_slack, db=mock_db_session)
        
        with patch('app.tools.slack_search_tool.requests.get') as mock_get:
            mock_response = MagicMock()
            mock_response.json.return_value = {'ok': True, 'messages': {'matches': []}}
            mock_get.return_value = mock_response
            
            tool._run(query=query)
            
            # Verify headers
            call_args = mock_get.call_args
            headers = call_args[1]['headers']
            assert 'Authorization' in headers
            assert headers['Authorization'].startswith('Bearer ')
    
    @given(query=valid_slack_query())
    @settings(max_examples=10, deadline=2000, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_slack_search_handles_network_errors(self, query, mock_db_session, mock_user_with_slack):
        """Property: Handles network errors gracefully."""
        tool = SlackSearchTool(user=mock_user_with_slack, db=mock_db_session)
        
        with patch('app.tools.slack_search_tool.requests.get') as mock_get:
            mock_get.side_effect = Exception("Network Error")
            
            result = tool._run(query=query)
            
            assert isinstance(result, str)
            assert "error" in result.lower()


@pytest.fixture
def mock_user_with_slack(mock_user, mock_db_session):
    """Create a mock user with Slack integration."""
    slack_integration = Integration(
        id=1,
        user_id=mock_user.id,
        provider="slack",
        access_token="xoxp-mock-slack-token",
        refresh_token=None,
        expires_at=None,
        scope="search:read"
    )
    mock_user.integrations = [slack_integration]
    return mock_user
