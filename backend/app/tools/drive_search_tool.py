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
    max_results: int = Field(default=20, description="Maximum number of results to return")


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
    
    def _run(self, query: str, max_results: int = 20) -> str:
        """Execute Drive search."""
        try:
            # Get user's Drive integration
            drive_integration = next(
                (i for i in self.user.integrations if i.provider == "drive"),
                None
            )
            
            if not drive_integration:
                return "Google Drive is not connected. Please connect your Google account first."
            
            # Check if token needs refresh
            if drive_integration.expires_at and drive_integration.expires_at < datetime.utcnow():
                logger.info(f"Refreshing expired Google token for user {self.user.id}")
                refresh_google_token(self.db, drive_integration)
                self.db.refresh(drive_integration)
            
            # Build credentials
            import os
            creds = Credentials(
                token=drive_integration.access_token,
                refresh_token=drive_integration.refresh_token,
                token_uri="https://oauth2.googleapis.com/token",
                client_id=os.getenv("GOOGLE_CLIENT_ID"),
                client_secret=os.getenv("GOOGLE_CLIENT_SECRET")
            )
            
            # Build Drive service
            service = build('drive', 'v3', credentials=creds)
            
            # Build search query - search in name and full text
            search_query = f"(name contains '{query}' or fullText contains '{query}')"
            
            # Search for files
            results = service.files().list(
                q=search_query,
                pageSize=max_results,
                fields="files(id, name, mimeType, webViewLink, modifiedTime, owners, description, size, iconLink, thumbnailLink)",
                orderBy="modifiedTime desc"
            ).execute()
            
            files = results.get('files', [])
            
            if not files:
                return f"No files found matching '{query}' in Google Drive."
            
            # Store structured metadata for frontend
            self._file_metadata = []
            
            # Format results
            output = f"Found {len(files)} file(s) in Google Drive:\n\n"
            for file in files:
                name = file.get('name', 'Untitled')
                mime_type = file.get('mimeType', 'unknown')
                link = file.get('webViewLink', 'No link')
                modified = file.get('modifiedTime', 'Unknown')
                owners = file.get('owners', [])
                owner_name = owners[0].get('displayName', 'Unknown') if owners else 'Unknown'
                owner_email = owners[0].get('emailAddress', '') if owners else ''
                description = file.get('description', '')
                size = file.get('size', 0)
                icon_link = file.get('iconLink', '')
                thumbnail_link = file.get('thumbnailLink', '')
                
                # Map mime type to file type and icon
                file_type_info = self._get_file_type_info(mime_type)
                
                # Format file size
                size_display = self._format_file_size(int(size)) if size else ''
                
                # Format modified time
                modified_display = self._format_date(modified)
                
                # Store metadata for frontend
                self._file_metadata.append({
                    "id": file.get('id'),
                    "name": name,
                    "type": file_type_info["type"],
                    "icon": file_type_info["icon"],
                    "color": file_type_info["color"],
                    "link": link,
                    "owner": owner_name,
                    "owner_email": owner_email,
                    "modified": modified_display,
                    "size": size_display,
                    "description": description[:150] if description else "",
                    "thumbnail": thumbnail_link
                })
                
                # Format text output
                output += f"{file_type_info['icon']} **{name}**\n"
                output += f"   Type: {file_type_info['type']}"
                if size_display:
                    output += f" • Size: {size_display}"
                output += f"\n"
                output += f"   Owner: {owner_name}\n"
                output += f"   Modified: {modified_display}\n"
                if description:
                    output += f"   Description: {description[:100]}...\n"
                output += f"   [Open in Drive]({link})\n\n"
            
            return output
            
        except Exception as e:
            logger.error(f"Error searching Google Drive: {str(e)}")
            return f"Error searching Google Drive: {str(e)}"
    
    def _get_file_type_info(self, mime_type: str) -> dict:
        """Map MIME type to display info."""
        mime_map = {
            "application/pdf": {"type": "PDF", "icon": "📕", "color": "#EA4335"},
            "application/vnd.google-apps.document": {"type": "DOC", "icon": "📘", "color": "#4285F4"},
            "application/vnd.google-apps.spreadsheet": {"type": "SHEET", "icon": "📗", "color": "#0F9D58"},
            "application/vnd.google-apps.presentation": {"type": "SLIDES", "icon": "📙", "color": "#F4B400"},
            "application/vnd.google-apps.form": {"type": "FORM", "icon": "📋", "color": "#673AB7"},
            "application/vnd.google-apps.folder": {"type": "FOLDER", "icon": "📁", "color": "#5F6368"},
            "image/": {"type": "IMAGE", "icon": "🖼️", "color": "#34A853"},
            "video/": {"type": "VIDEO", "icon": "🎥", "color": "#EA4335"},
            "text/": {"type": "TEXT", "icon": "📝", "color": "#5F6368"},
        }
        
        for key, info in mime_map.items():
            if mime_type.startswith(key):
                return info
        
        return {"type": "FILE", "icon": "📄", "color": "#5F6368"}
    
    def _format_file_size(self, size_bytes: int) -> str:
        """Format file size in human-readable format."""
        if size_bytes < 1024:
            return f"{size_bytes} B"
        elif size_bytes < 1024 * 1024:
            return f"{size_bytes / 1024:.1f} KB"
        elif size_bytes < 1024 * 1024 * 1024:
            return f"{size_bytes / (1024 * 1024):.1f} MB"
        else:
            return f"{size_bytes / (1024 * 1024 * 1024):.1f} GB"
    
    def _format_date(self, date_str: str) -> str:
        """Format ISO date to readable format."""
        try:
            from datetime import datetime
            dt = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
            return dt.strftime('%b %d, %Y')
        except:
            return date_str
    
    def get_sources(self) -> list:
        """Return structured metadata for frontend display."""
        return [
            {
                "tool": "drive",
                "type": "file",
                "title": item["name"],
                "subtitle": f"{item['owner']} • {item['modified']}",
                "url": item["link"],
                "metadata": {
                    "fileType": item["type"],
                    "icon": item["icon"],
                    "color": item["color"],
                    "size": item["size"],
                    "description": item["description"],
                    "thumbnail": item["thumbnail"]
                },
                "status": "success"
            }
            for item in getattr(self, '_file_metadata', [])
        ]
    
    async def _arun(self, query: str, max_results: int = 20) -> str:
        """Async version - not implemented."""
        return self._run(query, max_results)
