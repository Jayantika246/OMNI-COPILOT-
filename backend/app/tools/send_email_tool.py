"""
SendEmailTool - LangChain tool for sending emails via Gmail.
"""
import base64
import httpx
from typing import Any, Type, List, Dict
from datetime import datetime
from email.mime.text import MIMEText
from langchain_core.tools import BaseTool
from langchain_core.callbacks import CallbackManagerForToolRun, AsyncCallbackManagerForToolRun
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from app.models.integration import Integration


class SendEmailInput(BaseModel):
    """Input schema for sending email."""
    to: str = Field(description="Recipient email address (e.g., user@example.com)")
    subject: str = Field(description="Email subject line")
    body: str = Field(description="Email body content (plain text)")


class SendEmailTool(BaseTool):
    """Tool for sending emails using the Gmail API."""
    
    name: str = "send_email"
    description: str = """Send an email via Gmail. Use this tool when the user wants to send, compose, or email someone. 
    Requires: recipient email address (to), subject line, and message body.
    Example queries: 'send an email to john@example.com', 'email someone about the meeting', 'compose a message'."""
    args_schema: Type[BaseModel] = SendEmailInput
    
    # Custom fields (not part of Pydantic validation)
    db: Any = Field(default=None, exclude=True)
    user_id: int = Field(default=0, exclude=True)
    
    class Config:
        arbitrary_types_allowed = True
    
    def __init__(self, db: Session, user_id: int, **kwargs):
        """Initialize the send email tool."""
        super().__init__(**kwargs)
        object.__setattr__(self, 'db', db)
        object.__setattr__(self, 'user_id', user_id)
    
    def _run(self, to: str, subject: str, body: str) -> str:
        """
        Send email synchronously.
        
        Args:
            to: Recipient email address
            subject: Email subject
            body: Email body content
            
        Returns:
            Confirmation message
        """
        import asyncio
        return asyncio.run(self._arun(to, subject, body))
    
    async def _arun(self, to: str, subject: str, body: str) -> str:
        """
        Send email asynchronously.
        
        Args:
            to: Recipient email address
            subject: Email subject
            body: Email body content
            
        Returns:
            Confirmation message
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
            
            # Create the email message
            message = MIMEText(body)
            message['to'] = to
            message['subject'] = subject
            
            # Encode the message in base64url format
            raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode('utf-8')
            
            # Send via Gmail API
            async with httpx.AsyncClient() as client:
                send_response = await client.post(
                    "https://gmail.googleapis.com/gmail/v1/users/me/messages/send",
                    headers={
                        "Authorization": f"Bearer {access_token}",
                        "Content-Type": "application/json"
                    },
                    json={"raw": raw_message},
                    timeout=30.0
                )
                
                if send_response.status_code == 401:
                    # Token might be invalid, try refreshing
                    from app.services.integration_service import IntegrationService
                    access_token = await IntegrationService.refresh_token(self.db, integration)
                    send_response = await client.post(
                        "https://gmail.googleapis.com/gmail/v1/users/me/messages/send",
                        headers={
                            "Authorization": f"Bearer {access_token}",
                            "Content-Type": "application/json"
                        },
                        json={"raw": raw_message},
                        timeout=30.0
                    )
                
                if send_response.status_code == 403:
                    error_data = send_response.json()
                    if "ACCESS_TOKEN_SCOPE_INSUFFICIENT" in str(error_data):
                        return ("❌ Gmail send permission not granted. Please reconnect Gmail:\n"
                                "1. Go to Integrations panel\n"
                                "2. Disconnect Gmail\n"
                                "3. Connect Gmail again\n"
                                "4. Approve 'Send email' permission")
                    return f"Permission denied: {send_response.text}"
                
                if send_response.status_code != 200:
                    return f"Failed to send email: {send_response.status_code} - {send_response.text}"
                
                response_data = send_response.json()
                message_id = response_data.get("id", "unknown")
                
                # Store metadata for sources
                self._email_metadata = [{
                    "to": to,
                    "subject": subject,
                    "body": body,
                    "message_id": message_id,
                    "timestamp": datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%S.%fZ'),
                    "status": "sent"
                }]
                
                return f"✅ Email sent successfully to {to}\nSubject: {subject}\nMessage ID: {message_id}"
                
        except Exception as e:
            return f"Error sending email: {str(e)}"
    
    def get_sources(self) -> List[Dict[str, str]]:
        """
        Extract source metadata for display in UI.
        
        Returns:
            List of source metadata dictionaries
        """
        sources = []
        for email in getattr(self, '_email_metadata', []):
            sources.append({
                "tool": "gmail",
                "type": "email_sent",
                "title": f"Email sent: {email['subject']}",
                "subtitle": f"To: {email['to']}",
                "url": f"https://mail.google.com/mail/u/0/#sent",
                "metadata": {
                    "to": email["to"],
                    "subject": email["subject"],
                    "body": email["body"][:200],
                    "message_id": email["message_id"],
                    "timestamp": email.get("timestamp")
                },
                "status": "✅ Sent"
            })
        return sources
