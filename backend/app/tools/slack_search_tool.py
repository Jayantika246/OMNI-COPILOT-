"""Slack search tool for retrieving messages and conversations."""
from typing import Optional, Type
from pydantic import BaseModel, Field
from langchain.tools import BaseTool
from sqlalchemy.orm import Session
import requests
import logging

from ..models.user import User

logger = logging.getLogger(__name__)


class SlackSearchInput(BaseModel):
    """Input schema for Slack search."""
    query: str = Field(description="Search query for Slack messages")
    max_results: int = Field(default=10, description="Maximum number of results to return")


class SlackSearchTool(BaseTool):
    """Tool for searching Slack messages and conversations."""
    
    name: str = "slack_search"
    description: str = (
        "Search Slack for messages and conversations. "
        "Returns message text, authors, channels, and timestamps. "
        "Use this when the user asks about Slack messages, conversations, or team communications."
    )
    args_schema: Type[BaseModel] = SlackSearchInput
    user: User
    db: Session
    
    class Config:
        arbitrary_types_allowed = True
    
    def _run(self, query: str, max_results: int = 10) -> str:
        """Execute Slack search."""
        try:
            # Get user's Slack integration
            slack_integration = next(
                (i for i in self.user.integrations if i.provider == "slack"),
                None
            )
            
            if not slack_integration:
                return "Slack is not connected. Please connect your Slack workspace first."
            
            # Slack API endpoint
            url = "https://slack.com/api/search.messages"
            
            headers = {
                "Authorization": f"Bearer {slack_integration.access_token}",
                "Content-Type": "application/x-www-form-urlencoded"
            }
            
            params = {
                "query": query,
                "count": min(max_results, 100),  # Slack max is 100
                "sort": "timestamp",
                "sort_dir": "desc"
            }
            
            response = requests.get(url, params=params, headers=headers, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            if not data.get('ok'):
                error_msg = data.get('error', 'Unknown error')
                return f"Slack API error: {error_msg}"
            
            messages = data.get('messages', {}).get('matches', [])
            
            if not messages:
                return f"No messages found matching '{query}' in Slack."
            
            # Format results
            output = f"Found {len(messages)} message(s) in Slack:\n\n"
            for msg in messages:
                text = msg.get('text', 'No text')
                username = msg.get('username', 'Unknown user')
                channel_name = msg.get('channel', {}).get('name', 'Unknown channel')
                timestamp = msg.get('ts', 'Unknown time')
                permalink = msg.get('permalink', '')
                
                # Format timestamp
                try:
                    from datetime import datetime
                    ts_float = float(timestamp)
                    dt = datetime.fromtimestamp(ts_float)
                    time_display = dt.strftime('%Y-%m-%d %I:%M %p')
                except:
                    time_display = timestamp
                
                # Truncate long messages
                if len(text) > 200:
                    text = text[:200] + "..."
                
                output += f"💬 **{username}** in #{channel_name}\n"
                output += f"   Time: {time_display}\n"
                output += f"   Message: {text}\n"
                if permalink:
                    output += f"   Link: {permalink}\n"
                output += "\n"
            
            return output
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error searching Slack: {str(e)}")
            return f"Error searching Slack: {str(e)}"
        except Exception as e:
            logger.error(f"Unexpected error searching Slack: {str(e)}")
            return f"Error searching Slack: {str(e)}"
    
    async def _arun(self, query: str, max_results: int = 10) -> str:
        """Async version - not implemented."""
        return self._run(query, max_results)
