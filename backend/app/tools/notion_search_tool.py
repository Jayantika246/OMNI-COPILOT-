"""Notion search tool for retrieving pages and databases."""
from typing import Optional, Type
from pydantic import BaseModel, Field
from langchain.tools import BaseTool
from sqlalchemy.orm import Session
import requests
import logging

from ..models.user import User

logger = logging.getLogger(__name__)


class NotionSearchInput(BaseModel):
    """Input schema for Notion search."""
    query: str = Field(description="Search query for Notion pages and databases")
    max_results: int = Field(default=10, description="Maximum number of results to return")


class NotionSearchTool(BaseTool):
    """Tool for searching Notion pages and databases."""
    
    name: str = "notion_search"
    description: str = (
        "Search Notion for pages, databases, and content. "
        "Returns page titles, URLs, and snippets. "
        "Use this when the user asks about notes, wikis, or Notion content."
    )
    args_schema: Type[BaseModel] = NotionSearchInput
    user: User
    db: Session
    
    class Config:
        arbitrary_types_allowed = True
    
    def _run(self, query: str, max_results: int = 10) -> str:
        """Execute Notion search."""
        try:
            # Get user's Notion integration
            notion_integration = next(
                (i for i in self.user.integrations if i.provider == "notion"),
                None
            )
            
            if not notion_integration:
                return "Notion is not connected. Please connect your Notion account first."
            
            # Notion API endpoint
            url = "https://api.notion.com/v1/search"
            
            headers = {
                "Authorization": f"Bearer {notion_integration.access_token}",
                "Notion-Version": "2022-06-28",
                "Content-Type": "application/json"
            }
            
            payload = {
                "query": query,
                "page_size": min(max_results, 100),  # Notion max is 100
                "filter": {
                    "property": "object",
                    "value": "page"
                },
                "sort": {
                    "direction": "descending",
                    "timestamp": "last_edited_time"
                }
            }
            
            response = requests.post(url, json=payload, headers=headers, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            results = data.get('results', [])
            
            if not results:
                return f"No pages found matching '{query}' in Notion."
            
            # Format results
            output = f"Found {len(results)} page(s) in Notion:\n\n"
            for page in results:
                # Extract title
                title_property = page.get('properties', {}).get('title', {})
                title_content = title_property.get('title', [])
                title = title_content[0].get('plain_text', 'Untitled') if title_content else 'Untitled'
                
                # Get URL
                url = page.get('url', 'No URL')
                
                # Get last edited time
                last_edited = page.get('last_edited_time', 'Unknown')
                
                # Get icon if available
                icon = page.get('icon', {})
                icon_display = ''
                if icon:
                    if icon.get('type') == 'emoji':
                        icon_display = icon.get('emoji', '📄')
                    else:
                        icon_display = '📄'
                else:
                    icon_display = '📄'
                
                output += f"{icon_display} **{title}**\n"
                output += f"   Last edited: {last_edited}\n"
                output += f"   Link: {url}\n\n"
            
            return output
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error searching Notion: {str(e)}")
            return f"Error searching Notion: {str(e)}"
        except Exception as e:
            logger.error(f"Unexpected error searching Notion: {str(e)}")
            return f"Error searching Notion: {str(e)}"
    
    async def _arun(self, query: str, max_results: int = 10) -> str:
        """Async version - not implemented."""
        return self._run(query, max_results)
