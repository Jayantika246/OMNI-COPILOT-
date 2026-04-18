"""Property-based tests for DriveSearchTool."""
import pytest
from hypothesis import given, strategies as st, assume, settings, HealthCheck
from unittest.mock import Mock, MagicMock, patch
from datetime import datetime, timedelta

from app.tools.drive_search_tool import DriveSearchTool, DriveSearchInput
from app.models.user import User
from app.models.integration import Integration


# Strategies
@st.composite
def valid_drive_query(draw):
    """Generate valid Drive search queries."""
    query_types = [
        st.text(min_size=1, max_size=100, alphabet=st.characters(blacklist_categories=('Cs', 'Cc'))),
        st.from_regex(r'[a-zA-Z0-9 ]{1,50}', fullmatch=True),
        st.sampled_from(['report', 'presentation', 'budget', 'meeting notes', 'Q4 2024'])
    ]
    return draw(st.one_of(*query_types))


@st.composite
def mock_drive_file(draw):
    """Generate mock Drive file data."""
    return {
        'id': draw(st.text(min_size=10, max_size=50)),
        'name': draw(st.text(min_size=1, max_size=100)),
        'mimeType': draw(st.sampled_from([
            'application/vnd.google-apps.document',
            'application/vnd.google-apps.spreadsheet',
            'application/vnd.google-apps.presentation',
            'application/pdf',
            'text/plain'
        ])),
        'webViewLink': draw(st.from_regex(r'https://drive\.google\.com/[a-zA-Z0-9/]+', fullmatch=True)),
        'modifiedTime': draw(st.datetimes(min_value=datetime(2020, 1, 1))).isoformat(),
        'owners': [{'displayName': draw(st.text(min_size=1, max_size=50))}],
        'description': draw(st.text(max_size=200))
    }


class TestDriveSearchToolProperties:
    """Property-based tests for Drive search tool."""
    
    @given(query=valid_drive_query(), max_results=st.integers(min_value=1, max_value=50))
    @settings(max_examples=20, deadline=2000, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_drive_search_returns_string(self, query, max_results, mock_db_session, mock_user_with_google):
        """Property: Drive search always returns a string response."""
        tool = DriveSearchTool(user=mock_user_with_google, db=mock_db_session)
        
        with patch('app.tools.drive_search_tool.build') as mock_build:
            mock_service = MagicMock()
            mock_build.return_value = mock_service
            mock_service.files().list().execute.return_value = {'files': []}
            
            result = tool._run(query=query, max_results=max_results)
            
            assert isinstance(result, str)
            assert len(result) > 0
    
    @given(query=valid_drive_query())
    @settings(max_examples=15, deadline=2000, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_drive_search_without_integration(self, query, mock_db_session, mock_user):
        """Property: Returns error message when Google not connected."""
        tool = DriveSearchTool(user=mock_user, db=mock_db_session)
        
        result = tool._run(query=query)
        
        assert isinstance(result, str)
        assert "not connected" in result.lower() or "connect" in result.lower()
    
    @given(
        query=valid_drive_query(),
        files=st.lists(mock_drive_file(), min_size=1, max_size=10)
    )
    @settings(max_examples=15, deadline=2000, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_drive_search_formats_results(self, query, files, mock_db_session, mock_user_with_google):
        """Property: Results contain file names and links."""
        tool = DriveSearchTool(user=mock_user_with_google, db=mock_db_session)
        
        with patch('app.tools.drive_search_tool.build') as mock_build:
            mock_service = MagicMock()
            mock_build.return_value = mock_service
            mock_service.files().list().execute.return_value = {'files': files}
            
            result = tool._run(query=query)
            
            assert isinstance(result, str)
            # Check that file names appear in results
            for file in files[:3]:  # Check first 3 files
                assert file['name'] in result or len(file['name']) > 100
            # Check that links are included
            assert 'Link:' in result or 'link' in result.lower()
    
    @given(query=valid_drive_query())
    @settings(max_examples=15, deadline=2000, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_drive_search_handles_no_results(self, query, mock_db_session, mock_user_with_google):
        """Property: Handles empty results gracefully."""
        tool = DriveSearchTool(user=mock_user_with_google, db=mock_db_session)
        
        with patch('app.tools.drive_search_tool.build') as mock_build:
            mock_service = MagicMock()
            mock_build.return_value = mock_service
            mock_service.files().list().execute.return_value = {'files': []}
            
            result = tool._run(query=query)
            
            assert isinstance(result, str)
            assert "no files" in result.lower() or "not found" in result.lower()
    
    @given(query=valid_drive_query())
    @settings(max_examples=15, deadline=2000, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_drive_search_handles_expired_token(self, query, mock_db_session, mock_user_with_google):
        """Property: Refreshes expired tokens before searching."""
        # Set token as expired
        google_integration = next(i for i in mock_user_with_google.integrations if i.provider == "google")
        google_integration.expires_at = datetime.utcnow() - timedelta(hours=1)
        
        tool = DriveSearchTool(user=mock_user_with_google, db=mock_db_session)
        
        with patch('app.tools.drive_search_tool.refresh_google_token') as mock_refresh, \
             patch('app.tools.drive_search_tool.build') as mock_build:
            mock_service = MagicMock()
            mock_build.return_value = mock_service
            mock_service.files().list().execute.return_value = {'files': []}
            
            result = tool._run(query=query)
            
            # Should have attempted token refresh
            mock_refresh.assert_called_once()
            assert isinstance(result, str)
    
    @given(query=valid_drive_query())
    @settings(max_examples=10, deadline=2000, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_drive_search_handles_api_errors(self, query, mock_db_session, mock_user_with_google):
        """Property: Handles API errors gracefully."""
        tool = DriveSearchTool(user=mock_user_with_google, db=mock_db_session)
        
        with patch('app.tools.drive_search_tool.build') as mock_build:
            mock_build.side_effect = Exception("API Error")
            
            result = tool._run(query=query)
            
            assert isinstance(result, str)
            assert "error" in result.lower()
    
    @given(
        query=valid_drive_query(),
        max_results=st.integers(min_value=1, max_value=50)
    )
    @settings(max_examples=15, deadline=2000, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_drive_search_respects_max_results(self, query, max_results, mock_db_session, mock_user_with_google):
        """Property: Respects max_results parameter."""
        tool = DriveSearchTool(user=mock_user_with_google, db=mock_db_session)
        
        with patch('app.tools.drive_search_tool.build') as mock_build:
            mock_service = MagicMock()
            mock_build.return_value = mock_service
            mock_list = mock_service.files().list
            mock_list().execute.return_value = {'files': []}
            
            tool._run(query=query, max_results=max_results)
            
            # Verify pageSize parameter was set correctly
            call_kwargs = mock_list.call_args[1]
            assert call_kwargs['pageSize'] == max_results


@pytest.fixture
def mock_user_with_google(mock_user, mock_db_session):
    """Create a mock user with Google integration."""
    google_integration = Integration(
        id=1,
        user_id=mock_user.id,
        provider="google",
        access_token="mock_access_token",
        refresh_token="mock_refresh_token",
        expires_at=datetime.utcnow() + timedelta(hours=1),
        scope="https://www.googleapis.com/auth/drive.readonly"
    )
    mock_user.integrations = [google_integration]
    return mock_user
