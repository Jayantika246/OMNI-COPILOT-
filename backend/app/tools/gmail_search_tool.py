"""
GmailSearchTool - LangChain tool for searching Gmail messages.
"""
import os
import httpx
from typing import Optional, Dict, Any, List, Type
from datetime import datetime
from langchain_core.tools import BaseTool
from langchain_core.callbacks import CallbackManagerForToolRun, AsyncCallbackManagerForToolRun
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from app.models.integration import Integration


class GmailSearchInput(BaseModel):
    """Input schema for Gmail search."""
    query: str = Field(description="Search query for Gmail messages")
    days_ago: Optional[int] = Field(default=None, description="Filter emails from the last N days (e.g., 7 for last week, 30 for last month)")
    start_date: Optional[str] = Field(default=None, description="Start date in YYYY-MM-DD format (e.g., '2024-01-01')")
    end_date: Optional[str] = Field(default=None, description="End date in YYYY-MM-DD format (e.g., '2024-12-31')")


class GmailSearchTool(BaseTool):
    """Tool for searching Gmail messages using the Gmail API."""
    
    name: str = "gmail_search"
    description: str = """Search Gmail for email threads and messages. Use this tool to find emails, check inbox, or search for specific conversations.
    
    Supports smart patterns:
    - "emails from [sender]" - Search by sender (e.g., "emails from Indeed", "from LinkedIn")
    - "emails about [topic]" - Search by subject/content (e.g., "emails about jobs", "about meetings")
    - "show all emails" - Show inbox emails
    - "unread emails" - Show only unread messages
    
    Supports date filtering:
    - Use 'days_ago' for relative dates (e.g., 7 for last week, 30 for last month)
    - Use 'start_date' and 'end_date' for specific date ranges (YYYY-MM-DD format)
    
    Examples: 'emails from Indeed', 'unread emails from last 7 days', 'emails about jobs from LinkedIn', 'show all emails from this week'"""
    args_schema: Type[BaseModel] = GmailSearchInput
    
    # Custom fields (not part of Pydantic validation)
    db: Any = Field(default=None, exclude=True)
    user_id: int = Field(default=0, exclude=True)
    
    class Config:
        arbitrary_types_allowed = True
    
    def __init__(self, db: Session, user_id: int, **kwargs):
        """Initialize the Gmail search tool."""
        super().__init__(**kwargs)
        object.__setattr__(self, 'db', db)
        object.__setattr__(self, 'user_id', user_id)
    
    def _run(self, query: str, days_ago: Optional[int] = None, start_date: Optional[str] = None, end_date: Optional[str] = None) -> str:
        """
        Execute Gmail search synchronously.
        
        Args:
            query: Search query string
            days_ago: Filter emails from the last N days
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format
            
        Returns:
            Formatted string with search results and source metadata
        """
        import asyncio
        return asyncio.run(self._arun(query, days_ago, start_date, end_date))
    
    async def _arun(self, query: str, days_ago: Optional[int] = None, start_date: Optional[str] = None, end_date: Optional[str] = None) -> str:
        """
        Execute Gmail search asynchronously.
        
        Args:
            query: Search query string
            days_ago: Filter emails from the last N days
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format
            
        Returns:
            Formatted string with search results and source metadata
        """
        try:
            # Fetch Gmail OAuth token from database
            integration = self.db.query(Integration).filter(
                Integration.user_id == self.user_id,
                Integration.provider == "gmail"
            ).first()
            
            if not integration:
                return "Gmail integration not connected. Please connect Gmail first."
            
            # Check if token is expired and refresh if needed
            access_token = integration.access_token
            if integration.expires_at and integration.expires_at < datetime.utcnow():
                # Token expired, refresh it
                from app.services.integration_service import IntegrationService
                access_token = await IntegrationService.refresh_token(self.db, integration)
            
            # Build Gmail search query with date filters
            gmail_query = self._build_gmail_query(query, days_ago, start_date, end_date)
            
            # Call Gmail API v1 messages.list
            async with httpx.AsyncClient() as client:
                # First, get list of message IDs
                list_response = await client.get(
                    "https://gmail.googleapis.com/gmail/v1/users/me/messages",
                    headers={"Authorization": f"Bearer {access_token}"},
                    params={
                        "q": gmail_query,
                        "maxResults": 10
                    },
                    timeout=30.0
                )
                
                if list_response.status_code == 401:
                    # Token might be invalid, try refreshing
                    from app.services.integration_service import IntegrationService
                    access_token = await IntegrationService.refresh_token(self.db, integration)
                    list_response = await client.get(
                        "https://gmail.googleapis.com/gmail/v1/users/me/messages",
                        headers={"Authorization": f"Bearer {access_token}"},
                        params={
                            "q": gmail_query,
                            "maxResults": 10
                        },
                        timeout=30.0
                    )
                
                if list_response.status_code != 200:
                    return f"Gmail API error: {list_response.status_code} - {list_response.text}"
                
                list_data = list_response.json()
                messages = list_data.get("messages", [])
                
                if not messages:
                    return "No Gmail messages found matching your query."
                
                # Fetch details for each message
                detailed_results = []
                for msg in messages[:10]:  # Fetch up to 10 detailed results
                    msg_id = msg["id"]
                    detail_response = await client.get(
                        f"https://gmail.googleapis.com/gmail/v1/users/me/messages/{msg_id}",
                        headers={"Authorization": f"Bearer {access_token}"},
                        params={"format": "full"},
                        timeout=30.0
                    )
                    
                    if detail_response.status_code == 200:
                        msg_data = detail_response.json()
                        
                        # Extract headers
                        headers = msg_data.get("payload", {}).get("headers", [])
                        subject = next((h["value"] for h in headers if h["name"].lower() == "subject"), "No Subject")
                        from_email = next((h["value"] for h in headers if h["name"].lower() == "from"), "Unknown Sender")
                        date = next((h["value"] for h in headers if h["name"].lower() == "date"), "Unknown Date")
                        
                        # Extract snippet
                        snippet = msg_data.get("snippet", "")
                        
                        # Format date
                        formatted_date = self._format_email_date(date)
                        
                        # Extract sender name from email
                        sender_name = self._extract_sender_name(from_email)
                        
                        detailed_results.append({
                            "id": msg_id,
                            "subject": subject,
                            "from": from_email,
                            "sender_name": sender_name,
                            "date": date,
                            "formatted_date": formatted_date,
                            "snippet": snippet,
                            "url": f"https://mail.google.com/mail/u/0/#inbox/{msg_id}"
                        })
                
                # Store metadata for sources
                self._email_metadata = detailed_results
                
                # Format results for synthesizer
                formatted_results = self._format_results(detailed_results)
                return formatted_results
                
        except Exception as e:
            return f"Error searching Gmail: {str(e)}"
    
    def _format_results(self, results: List[Dict[str, Any]]) -> str:
        """
        Format Gmail results for the synthesizer node.
        
        Args:
            results: List of message dictionaries
            
        Returns:
            Formatted string with results
        """
        if not results:
            return "No Gmail messages found."
        
        formatted = f"Found {len(results)} Gmail message(s):\n\n"
        
        for i, msg in enumerate(results, 1):
            formatted += f"📧 **Email {i}**\n"
            formatted += f"   **Subject:** {msg['subject']}\n"
            formatted += f"   **From:** {msg['sender_name']}\n"
            formatted += f"   **Date:** {msg['formatted_date']}\n"
            formatted += f"   **Preview:** {msg['snippet'][:150]}...\n"
            formatted += f"   [Open in Gmail]({msg['url']})\n\n"
        
        return formatted
    
    def _build_gmail_query(self, query: str, days_ago: Optional[int] = None, start_date: Optional[str] = None, end_date: Optional[str] = None) -> str:
        """
        Build Gmail search query with date filters and smart pattern recognition.
        
        Gmail search operators:
        - after:YYYY/MM/DD - emails after this date
        - before:YYYY/MM/DD - emails before this date
        - newer_than:Nd - emails from last N days
        - from:sender - emails from specific sender
        - subject:text - emails with text in subject
        - in:inbox - emails in inbox
        - is:unread - unread emails
        
        Smart patterns:
        - "emails from [sender]" → from:sender
        - "emails about [topic]" → subject:topic OR topic
        - "show all emails" → in:inbox
        - "unread emails" → is:unread
        
        Args:
            query: Base search query
            days_ago: Filter emails from the last N days
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format
            
        Returns:
            Gmail search query string
        """
        import re
        
        # Start with the base query
        gmail_query = query.lower().strip()
        
        # Smart pattern recognition
        # Pattern 1: "emails from [sender]" or "from [sender]"
        from_pattern = re.search(r'\b(?:emails?\s+)?from\s+([a-zA-Z0-9@._-]+)', gmail_query, re.IGNORECASE)
        if from_pattern:
            sender = from_pattern.group(1).lower()
            # Remove the matched pattern from query
            gmail_query = re.sub(r'\b(?:emails?\s+)?from\s+[a-zA-Z0-9@._-]+', '', gmail_query, flags=re.IGNORECASE).strip()
            # Add Gmail from: operator
            gmail_query = f"from:{sender} {gmail_query}".strip()
        
        # Pattern 2: "emails about [topic]" or "about [topic]"
        about_pattern = re.search(r'\b(?:emails?\s+)?about\s+([a-zA-Z0-9_-]+)', gmail_query, re.IGNORECASE)
        if about_pattern:
            topic = about_pattern.group(1)
            # Remove the matched pattern from query
            gmail_query = re.sub(r'\b(?:emails?\s+)?about\s+[a-zA-Z0-9_-]+', '', gmail_query, flags=re.IGNORECASE).strip()
            # Add both subject and general search
            gmail_query = f"(subject:{topic} OR {topic}) {gmail_query}".strip()
        
        # Pattern 3: "show all emails" or "all emails"
        if re.search(r'\b(?:show\s+)?all\s+emails?\b', gmail_query, re.IGNORECASE):
            # Remove the matched pattern
            gmail_query = re.sub(r'\b(?:show\s+)?all\s+emails?\b', '', gmail_query, flags=re.IGNORECASE).strip()
            # Add inbox filter
            gmail_query = f"in:inbox {gmail_query}".strip()
        
        # Pattern 4: "unread emails" or "unread"
        if re.search(r'\bunread\s+emails?\b|\bunread\b', gmail_query, re.IGNORECASE):
            # Remove the matched pattern
            gmail_query = re.sub(r'\bunread\s+emails?\b|\bunread\b', '', gmail_query, flags=re.IGNORECASE).strip()
            # Add unread filter
            gmail_query = f"is:unread {gmail_query}".strip()
        
        # Clean up extra whitespace
        gmail_query = ' '.join(gmail_query.split())
        
        # If query is empty after pattern matching, default to inbox
        if not gmail_query:
            gmail_query = "in:inbox"
        
        # Add date filters
        # Priority: days_ago > start_date/end_date
        if days_ago:
            # Use Gmail's newer_than operator
            gmail_query += f" newer_than:{days_ago}d"
        else:
            # Use specific date range
            if start_date:
                # Convert YYYY-MM-DD to YYYY/MM/DD for Gmail
                formatted_start = start_date.replace('-', '/')
                gmail_query += f" after:{formatted_start}"
            
            if end_date:
                # Convert YYYY-MM-DD to YYYY/MM/DD for Gmail
                formatted_end = end_date.replace('-', '/')
                gmail_query += f" before:{formatted_end}"
        
        return gmail_query.strip()
    
    def _format_email_date(self, date_str: str) -> str:
        """Format email date to readable format."""
        try:
            from email.utils import parsedate_to_datetime
            dt = parsedate_to_datetime(date_str)
            return dt.strftime('%b %d, %Y')
        except:
            return date_str
    
    def _extract_sender_name(self, from_email: str) -> str:
        """Extract sender name from email header."""
        # Format: "Name <email@example.com>" or just "email@example.com"
        if '<' in from_email:
            return from_email.split('<')[0].strip().strip('"')
        return from_email
    
    def get_sources(self) -> List[Dict[str, str]]:
        """
        Extract source metadata for display in UI.
        
        Returns:
            List of source metadata dictionaries
        """
        sources = []
        for msg in getattr(self, '_email_metadata', []):
            sources.append({
                "tool": "gmail",
                "type": "email",
                "title": msg["subject"],
                "subtitle": f"{msg['sender_name']} • {msg['formatted_date']}",
                "url": msg["url"],
                "metadata": {
                    "from": msg["from"],
                    "date": msg["date"],
                    "snippet": msg["snippet"][:200]
                },
                "status": "success"
            })
        return sources

