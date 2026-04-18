"""Property-based tests for CalendarFetchTool."""
import pytest
from hypothesis import given, strategies as st, assume, settings, HealthCheck
from unittest.mock import Mock, MagicMock, patch
from datetime import datetime, timedelta

from app.tools.calendar_fetch_tool import CalendarFetchTool, CalendarFetchInput
from app.models.user import User
from app.models.integration import Integration


# Strategies
@st.composite
def mock_calendar_event(draw):
    """Generate mock Calendar event data."""
    start_time = draw(st.datetimes(min_value=datetime.utcnow(), max_value=datetime.utcnow() + timedelta(days=30)))
    end_time = start_time + timedelta(hours=draw(st.integers(min_value=1, max_value=4)))
    
    return {
        'summary': draw(st.text(min_size=1, max_size=100)),
        'start': {
            'dateTime': start_time.isoformat() + 'Z',
            'timeZone': 'UTC'
        },
        'end': {
            'dateTime': end_time.isoformat() + 'Z',
            'timeZone': 'UTC'
        },
        'location': draw(st.one_of(st.none(), st.text(min_size=1, max_size=100))),
        'description': draw(st.text(max_size=200)),
        'attendees': draw(st.lists(
            st.fixed_dictionaries({'email': st.emails()}),
            max_size=5
        ))
    }


class TestCalendarFetchToolProperties:
    """Property-based tests for Calendar fetch tool."""
    
    @given(
        days_ahead=st.integers(min_value=1, max_value=30),
        max_results=st.integers(min_value=1, max_value=50)
    )
    @settings(max_examples=20, deadline=2000, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_calendar_fetch_returns_string(self, days_ahead, max_results, mock_db_session, mock_user_with_google):
        """Property: Calendar fetch always returns a string response."""
        tool = CalendarFetchTool(user=mock_user_with_google, db=mock_db_session)
        
        with patch('app.tools.calendar_fetch_tool.build') as mock_build:
            mock_service = MagicMock()
            mock_build.return_value = mock_service
            mock_service.events().list().execute.return_value = {'items': []}
            
            result = tool._run(days_ahead=days_ahead, max_results=max_results)
            
            assert isinstance(result, str)
            assert len(result) > 0
    
    @given(days_ahead=st.integers(min_value=1, max_value=30))
    @settings(max_examples=15, deadline=2000, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_calendar_fetch_without_integration(self, days_ahead, mock_db_session, mock_user):
        """Property: Returns error message when Google not connected."""
        tool = CalendarFetchTool(user=mock_user, db=mock_db_session)
        
        result = tool._run(days_ahead=days_ahead)
        
        assert isinstance(result, str)
        assert "not connected" in result.lower() or "connect" in result.lower()
    
    @given(events=st.lists(mock_calendar_event(), min_size=1, max_size=10))
    @settings(max_examples=15, deadline=2000, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_calendar_fetch_formats_results(self, events, mock_db_session, mock_user_with_google):
        """Property: Results contain event summaries and times."""
        tool = CalendarFetchTool(user=mock_user_with_google, db=mock_db_session)
        
        with patch('app.tools.calendar_fetch_tool.build') as mock_build:
            mock_service = MagicMock()
            mock_build.return_value = mock_service
            mock_service.events().list().execute.return_value = {'items': events}
            
            result = tool._run()
            
            assert isinstance(result, str)
            # Check that event summaries appear in results
            for event in events[:3]:  # Check first 3 events
                assert event['summary'] in result or len(event['summary']) > 100
            # Check that time information is included
            assert 'Time:' in result or 'time' in result.lower()
    
    @given(days_ahead=st.integers(min_value=1, max_value=30))
    @settings(max_examples=15, deadline=2000, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_calendar_fetch_handles_no_events(self, days_ahead, mock_db_session, mock_user_with_google):
        """Property: Handles empty results gracefully."""
        tool = CalendarFetchTool(user=mock_user_with_google, db=mock_db_session)
        
        with patch('app.tools.calendar_fetch_tool.build') as mock_build:
            mock_service = MagicMock()
            mock_build.return_value = mock_service
            mock_service.events().list().execute.return_value = {'items': []}
            
            result = tool._run(days_ahead=days_ahead)
            
            assert isinstance(result, str)
            assert "no upcoming events" in result.lower() or "not found" in result.lower()
            assert str(days_ahead) in result
    
    @given(days_ahead=st.integers(min_value=1, max_value=30))
    @settings(max_examples=15, deadline=2000, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_calendar_fetch_handles_expired_token(self, days_ahead, mock_db_session, mock_user_with_google):
        """Property: Refreshes expired tokens before fetching."""
        # Set token as expired
        google_integration = next(i for i in mock_user_with_google.integrations if i.provider == "google")
        google_integration.expires_at = datetime.utcnow() - timedelta(hours=1)
        
        tool = CalendarFetchTool(user=mock_user_with_google, db=mock_db_session)
        
        with patch('app.tools.calendar_fetch_tool.refresh_google_token') as mock_refresh, \
             patch('app.tools.calendar_fetch_tool.build') as mock_build:
            mock_service = MagicMock()
            mock_build.return_value = mock_service
            mock_service.events().list().execute.return_value = {'items': []}
            
            result = tool._run(days_ahead=days_ahead)
            
            # Should have attempted token refresh
            mock_refresh.assert_called_once()
            assert isinstance(result, str)
    
    @given(days_ahead=st.integers(min_value=1, max_value=30))
    @settings(max_examples=10, deadline=2000, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_calendar_fetch_handles_api_errors(self, days_ahead, mock_db_session, mock_user_with_google):
        """Property: Handles API errors gracefully."""
        tool = CalendarFetchTool(user=mock_user_with_google, db=mock_db_session)
        
        with patch('app.tools.calendar_fetch_tool.build') as mock_build:
            mock_build.side_effect = Exception("API Error")
            
            result = tool._run(days_ahead=days_ahead)
            
            assert isinstance(result, str)
            assert "error" in result.lower()
    
    @given(
        days_ahead=st.integers(min_value=1, max_value=30),
        max_results=st.integers(min_value=1, max_value=50)
    )
    @settings(max_examples=15, deadline=2000, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_calendar_fetch_respects_parameters(self, days_ahead, max_results, mock_db_session, mock_user_with_google):
        """Property: Respects days_ahead and max_results parameters."""
        tool = CalendarFetchTool(user=mock_user_with_google, db=mock_db_session)
        
        with patch('app.tools.calendar_fetch_tool.build') as mock_build:
            mock_service = MagicMock()
            mock_build.return_value = mock_service
            mock_list = mock_service.events().list
            mock_list().execute.return_value = {'items': []}
            
            tool._run(days_ahead=days_ahead, max_results=max_results)
            
            # Verify parameters were set correctly
            call_kwargs = mock_list.call_args[1]
            assert call_kwargs['maxResults'] == max_results
            # Verify time range is approximately correct
            assert 'timeMin' in call_kwargs
            assert 'timeMax' in call_kwargs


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
        scope="https://www.googleapis.com/auth/calendar.readonly"
    )
    mock_user.integrations = [google_integration]
    return mock_user
