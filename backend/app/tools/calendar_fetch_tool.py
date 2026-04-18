"""Google Calendar tool for retrieving events and schedules."""
from typing import Optional, Type
from pydantic import BaseModel, Field
from langchain.tools import BaseTool
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import logging

from ..models.user import User
from ..services.integration_service import refresh_google_token

logger = logging.getLogger(__name__)


class CalendarFetchInput(BaseModel):
    """Input schema for Calendar fetch."""
    days_ahead: int = Field(default=7, description="Number of days ahead to fetch events")
    max_results: int = Field(default=10, description="Maximum number of events to return")


class CalendarFetchTool(BaseTool):
    """Tool for fetching Google Calendar events."""
    
    name: str = "calendar_fetch"
    description: str = (
        "Fetch upcoming events from Google Calendar. "
        "Returns event titles, times, locations, and attendees. "
        "Use this when the user asks about their schedule, meetings, or calendar."
    )
    args_schema: Type[BaseModel] = CalendarFetchInput
    user: User
    db: Session
    
    class Config:
        arbitrary_types_allowed = True
    
    def _run(self, query: str = "", days_ahead: int = 7, max_results: int = 10, **kwargs) -> str:
        """Execute Calendar fetch."""
        try:
            # Parse query to determine time range
            query_lower = query.lower() if query else ""
            
            if "today" in query_lower:
                days_ahead = 1
            elif "tomorrow" in query_lower:
                days_ahead = 2
            elif "this week" in query_lower or "next week" in query_lower:
                days_ahead = 7
            elif "this month" in query_lower or "next month" in query_lower:
                days_ahead = 30
            # Default to 7 days if no specific time range
            
            # Get user's Calendar integration
            calendar_integration = next(
                (i for i in self.user.integrations if i.provider == "calendar"),
                None
            )
            
            if not calendar_integration:
                return "Google Calendar is not connected. Please connect your Google account first."
            
            # Check if token needs refresh
            if calendar_integration.expires_at and calendar_integration.expires_at < datetime.utcnow():
                logger.info(f"Refreshing expired Google token for user {self.user.id}")
                refresh_google_token(self.db, calendar_integration)
                self.db.refresh(calendar_integration)
            
            # Build credentials
            import os
            creds = Credentials(
                token=calendar_integration.access_token,
                refresh_token=calendar_integration.refresh_token,
                token_uri="https://oauth2.googleapis.com/token",
                client_id=os.getenv("GOOGLE_CLIENT_ID"),
                client_secret=os.getenv("GOOGLE_CLIENT_SECRET")
            )
            
            # Build Calendar service
            service = build('calendar', 'v3', credentials=creds)
            
            # Calculate time range
            now = datetime.utcnow()
            time_min = now.isoformat() + 'Z'
            time_max = (now + timedelta(days=days_ahead)).isoformat() + 'Z'
            
            # Fetch events
            events_result = service.events().list(
                calendarId='primary',
                timeMin=time_min,
                timeMax=time_max,
                maxResults=max_results,
                singleEvents=True,
                orderBy='startTime'
            ).execute()
            
            events = events_result.get('items', [])
            
            if not events:
                return f"No upcoming events found in the next {days_ahead} days."
            
            # Format results
            output = f"Found {len(events)} upcoming event(s):\n\n"
            for event in events:
                summary = event.get('summary', 'No title')
                start = event.get('start', {})
                end = event.get('end', {})
                location = event.get('location', '')
                attendees = event.get('attendees', [])
                description = event.get('description', '')
                
                # Parse start time
                start_time = start.get('dateTime', start.get('date', 'Unknown'))
                end_time = end.get('dateTime', end.get('date', 'Unknown'))
                
                # Format datetime for display
                try:
                    if 'T' in start_time:
                        start_dt = datetime.fromisoformat(start_time.replace('Z', '+00:00'))
                        start_display = start_dt.strftime('%Y-%m-%d %I:%M %p')
                    else:
                        start_display = start_time
                except:
                    start_display = start_time
                
                output += f"📅 **{summary}**\n"
                output += f"   Time: {start_display}\n"
                if location:
                    output += f"   Location: {location}\n"
                if attendees:
                    attendee_names = [a.get('email', 'Unknown') for a in attendees[:3]]
                    output += f"   Attendees: {', '.join(attendee_names)}"
                    if len(attendees) > 3:
                        output += f" (+{len(attendees) - 3} more)"
                    output += "\n"
                if description:
                    output += f"   Description: {description[:100]}...\n"
                output += "\n"
            
            return output
            
        except Exception as e:
            logger.error(f"Error fetching Google Calendar events: {str(e)}")
            return f"Error fetching Google Calendar events: {str(e)}"
    
    async def _arun(self, query: str = "", days_ahead: int = 7, max_results: int = 10, **kwargs) -> str:
        """Async version - not implemented."""
        return self._run(query, days_ahead, max_results)
