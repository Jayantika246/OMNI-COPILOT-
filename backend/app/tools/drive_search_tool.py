"""Google Drive search tool for retrieving documents and files."""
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


class DriveSearchInput(BaseModel):
    """Input schema for Drive search."""
    query: str = Field(description="Search query for Google Drive files")
    max_results: int = Field(default=10, description="Maximum number of results to return")


class DriveSearchTool(BaseTool):
    """Tool for searching Google Drive files and documents."""
    
    name: str = "drive_search"
    description: str = (
        "Search Google Drive for files and documents. "
        "Returns file names, types, links, and snippets. "
        "Use this when the user asks about documents, files, or Drive content."
    )
    args_schema: Type[BaseModel] = DriveSearchInput
    user: User
    db: Session
    
    class Config:
        arbitrary_types_allowed = True
    
    def _run(self, query: str, max_results: int = 10) -> str:
        """Execute Drive search."""
        try:
            # Get user's Google integration
            google_integration = next(
                (i for i in self.user.integrations if i.provider == "google"),
                None
            )
            
            if not google_integration:
                return "Google Drive is not connected. Please connect your Google account first."
            
            # Check if token needs refresh
            if google_integration.expires_at and google_integration.expires_at < datetime.utcnow():
                logger.info(f"Refreshing expired Google token for user {self.user.id}")
                refresh_google_token(self.db, google_integration)
                self.db.refresh(google_integration)
            
            # Build credentials
            import os
            creds = Credentials(
                token=google_integration.access_token,
                refresh_token=google_integration.refresh_token,
                token_uri="https://oauth2.googleapis.com/token",
                client_id=os.getenv("GOOGLE_CLIENT_ID"),
                client_secret=os.getenv("GOOGLE_CLIENT_SECRET")
            )
            
            # Build Drive service
            service = build('drive', 'v3', credentials=creds)
            
            # Search for files
            results = service.files().list(
                q=f"fullText contains '{query}'",
                pageSize=max_results,
                fields="files(id, name, mimeType, webViewLink, modifiedTime, owners, description)",
                orderBy="modifiedTime desc"
            ).execute()
            
            files = results.get('files', [])
            
            if not files:
                return f"No files found matching '{query}' in Google Drive."
            
            # Format results
            output = f"Found {len(files)} file(s) in Google Drive:\n\n"
            for file in files:
                name = file.get('name', 'Untitled')
                mime_type = file.get('mimeType', 'unknown')
                link = file.get('webViewLink', 'No link')
                modified = file.get('modifiedTime', 'Unknown')
                owners = file.get('owners', [])
                owner_name = owners[0].get('displayName', 'Unknown') if owners else 'Unknown'
                description = file.get('description', '')
                
                # Simplify mime type display
                file_type = mime_type.split('.')[-1] if '.' in mime_type else mime_type
                
                output += f"📄 **{name}**\n"
                output += f"   Type: {file_type}\n"
                output += f"   Owner: {owner_name}\n"
                output += f"   Modified: {modified}\n"
                if description:
                    output += f"   Description: {description[:100]}...\n"
                output += f"   Link: {link}\n\n"
            
            return output
            
        except Exception as e:
            logger.error(f"Error searching Google Drive: {str(e)}")
            return f"Error searching Google Drive: {str(e)}"
    
    async def _arun(self, query: str, max_results: int = 10) -> str:
        """Async version - not implemented."""
        return self._run(query, max_results)
