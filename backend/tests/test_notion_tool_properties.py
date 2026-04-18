"""Property-based tests for NotionSearchTool."""
import pytest
from hypothesis import given, strategies as st, assume, settings, HealthCheck
from unittest.mock import Mock, MagicMock, patch
from datetime import datetime

from app.tools.notion_search_tool import NotionSearchTool, NotionSearchInput
from app.models.user import User
from app.models.integration import Integration


# Strategies
@st.composite
def valid_notion_query(draw):
    """Generate valid Notion search queries."""
    query_types = [
        st.text(min_size=1, max_size=100, alphabet=st.characters(blacklist_categories=('Cs', 'Cc'))),
        st.from_regex(r'[a-zA-Z0-9 ]{1,50}', fullmatch=True),
        st.sampled_from(['project', 'meeting', 'documentation', 'roadmap', 'sprint'])
    ]
    return draw(st.one_of(*query_types))


@st.composite
def mock_notion_page(draw):
    """Generate mock Notion page data."""
    return {
        'object': 'page',
        'id': draw(st.text(min_size=10, max_size=50)),
        'properties': {
            'title': {
                'title': [{
                    'plain_text': draw(st.text(min_size=1, max_size=100))
                }]
            }
        },
        'url': draw(st.from_regex(r'https://www\.notion\.so/[a-zA-Z0-9-]+', fullmatch=True)),
        'last_edited_time': draw(st.datetimes(min_value=datetime(2020, 1, 1))).isoformat(),
        'icon': draw(st.one_of(
            st.none(),
            st.fixed_dictionaries({'type': st.just('emoji'), 'emoji': st.sampled_from(['📄', '📝', '📋', '🎯'])})
        ))
    }


class TestNotionSearchToolProperties:
    """Property-based tests for Notion search tool."""
    
    @given(query=valid_notion_query(), max_results=st.integers(min_value=1, max_value=50))
    @settings(max_examples=20, deadline=2000, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_notion_search_returns_string(self, query, max_results, mock_db_session, mock_user_with_notion):
        """Property: Notion search always returns a string response."""
        tool = NotionSearchTool(user=mock_user_with_notion, db=mock_db_session)
        
        with patch('app.tools.notion_search_tool.requests.post') as mock_post:
            mock_response = MagicMock()
            mock_response.json.return_value = {'results': []}
            mock_post.return_value = mock_response
            
            result = tool._run(query=query, max_results=max_results)
            
            assert isinstance(result, str)
            assert len(result) > 0
    
    @given(query=valid_notion_query())
    @settings(max_examples=15, deadline=2000, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_notion_search_without_integration(self, query, mock_db_session, mock_user):
        """Property: Returns error message when Notion not connected."""
        tool = NotionSearchTool(user=mock_user, db=mock_db_session)
        
        result = tool._run(query=query)
        
        assert isinstance(result, str)
        assert "not connected" in result.lower() or "connect" in result.lower()
    
    @given(
        query=valid_notion_query(),
        pages=st.lists(mock_notion_page(), min_size=1, max_size=10)
    )
    @settings(max_examples=15, deadline=2000, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_notion_search_formats_results(self, query, pages, mock_db_session, mock_user_with_notion):
        """Property: Results contain page titles and links."""
        tool = NotionSearchTool(user=mock_user_with_notion, db=mock_db_session)
        
        with patch('app.tools.notion_search_tool.requests.post') as mock_post:
            mock_response = MagicMock()
            mock_response.json.return_value = {'results': pages}
            mock_post.return_value = mock_response
            
            result = tool._run(query=query)
            
            assert isinstance(result, str)
            # Check that page titles appear in results
            for page in pages[:3]:  # Check first 3 pages
                title = page['properties']['title']['title'][0]['plain_text']
                assert title in result or len(title) > 100
            # Check that links are included
            assert 'Link:' in result or 'link' in result.lower()
    
    @given(query=valid_notion_query())
    @settings(max_examples=15, deadline=2000, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_notion_search_handles_no_results(self, query, mock_db_session, mock_user_with_notion):
        """Property: Handles empty results gracefully."""
        tool = NotionSearchTool(user=mock_user_with_notion, db=mock_db_session)
        
        with patch('app.tools.notion_search_tool.requests.post') as mock_post:
            mock_response = MagicMock()
            mock_response.json.return_value = {'results': []}
            mock_post.return_value = mock_response
            
            result = tool._run(query=query)
            
            assert isinstance(result, str)
            assert "no pages" in result.lower() or "not found" in result.lower()
    
    @given(query=valid_notion_query())
    @settings(max_examples=10, deadline=2000, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_notion_search_handles_api_errors(self, query, mock_db_session, mock_user_with_notion):
        """Property: Handles API errors gracefully."""
        tool = NotionSearchTool(user=mock_user_with_notion, db=mock_db_session)
        
        with patch('app.tools.notion_search_tool.requests.post') as mock_post:
            mock_post.side_effect = Exception("API Error")
            
            result = tool._run(query=query)
            
            assert isinstance(result, str)
            assert "error" in result.lower()
    
    @given(
        query=valid_notion_query(),
        max_results=st.integers(min_value=1, max_value=50)
    )
    @settings(max_examples=15, deadline=2000, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_notion_search_respects_max_results(self, query, max_results, mock_db_session, mock_user_with_notion):
        """Property: Respects max_results parameter."""
        tool = NotionSearchTool(user=mock_user_with_notion, db=mock_db_session)
        
        with patch('app.tools.notion_search_tool.requests.post') as mock_post:
            mock_response = MagicMock()
            mock_response.json.return_value = {'results': []}
            mock_post.return_value = mock_response
            
            tool._run(query=query, max_results=max_results)
            
            # Verify page_size parameter was set correctly
            call_args = mock_post.call_args
            payload = call_args[1]['json']
            assert payload['page_size'] == min(max_results, 100)
    
    @given(query=valid_notion_query())
    @settings(max_examples=15, deadline=2000, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_notion_search_includes_proper_headers(self, query, mock_db_session, mock_user_with_notion):
        """Property: Includes proper Notion API headers."""
        tool = NotionSearchTool(user=mock_user_with_notion, db=mock_db_session)
        
        with patch('app.tools.notion_search_tool.requests.post') as mock_post:
            mock_response = MagicMock()
            mock_response.json.return_value = {'results': []}
            mock_post.return_value = mock_response
            
            tool._run(query=query)
            
            # Verify headers
            call_args = mock_post.call_args
            headers = call_args[1]['headers']
            assert 'Authorization' in headers
            assert 'Notion-Version' in headers
            assert headers['Authorization'].startswith('Bearer ')


@pytest.fixture
def mock_user_with_notion(mock_user, mock_db_session):
    """Create a mock user with Notion integration."""
    notion_integration = Integration(
        id=1,
        user_id=mock_user.id,
        provider="notion",
        access_token="mock_notion_token",
        refresh_token=None,
        expires_at=None,
        scope="read_content"
    )
    mock_user.integrations = [notion_integration]
    return mock_user
