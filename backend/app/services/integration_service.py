import os
import httpx
import secrets
from typing import List, Dict
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from dotenv import load_dotenv
from app.models.integration import Integration

load_dotenv()

# Google OAuth configuration
GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID")
GOOGLE_CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET")
GOOGLE_AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"

# Notion OAuth configuration
NOTION_CLIENT_ID = os.getenv("NOTION_CLIENT_ID")
NOTION_CLIENT_SECRET = os.getenv("NOTION_CLIENT_SECRET")
NOTION_AUTH_URL = "https://api.notion.com/v1/oauth/authorize"
NOTION_TOKEN_URL = "https://api.notion.com/v1/oauth/token"

# Slack OAuth configuration
SLACK_CLIENT_ID = os.getenv("SLACK_CLIENT_ID")
SLACK_CLIENT_SECRET = os.getenv("SLACK_CLIENT_SECRET")
SLACK_AUTH_URL = "https://slack.com/oauth/v2/authorize"
SLACK_TOKEN_URL = "https://slack.com/api/oauth.v2.access"

# Discord OAuth configuration
DISCORD_CLIENT_ID = os.getenv("DISCORD_CLIENT_ID")
DISCORD_CLIENT_SECRET = os.getenv("DISCORD_CLIENT_SECRET")
DISCORD_AUTH_URL = "https://discord.com/api/oauth2/authorize"
DISCORD_TOKEN_URL = "https://discord.com/api/oauth2/token"

# GitHub OAuth configuration
GITHUB_CLIENT_ID = os.getenv("GITHUB_CLIENT_ID")
GITHUB_CLIENT_SECRET = os.getenv("GITHUB_CLIENT_SECRET")
GITHUB_AUTH_URL = "https://github.com/login/oauth/authorize"
GITHUB_TOKEN_URL = "https://github.com/login/oauth/access_token"

# Store state tokens temporarily (in production, use Redis or database)
_oauth_states: Dict[str, int] = {}


class IntegrationService:
    @staticmethod
    def get_user_integrations(db: Session, user_id: int) -> List[Integration]:
        """Get all integrations for a user"""
        return db.query(Integration).filter(Integration.user_id == user_id).all()

    @staticmethod
    def initiate_integration_oauth(provider: str, user_id: int) -> str:
        """Generate OAuth URL for integration provider"""
        # Generate state token for CSRF protection
        state = secrets.token_urlsafe(32)
        _oauth_states[state] = user_id
        
        base_redirect_uri = "http://localhost:8000/api/integrations/callback"
        
        if provider == "drive":
            redirect_uri = f"{base_redirect_uri}/google_drive"
            print(f"[OAUTH] Google Drive redirect URI: {redirect_uri}")
            params = {
                "client_id": GOOGLE_CLIENT_ID,
                "redirect_uri": redirect_uri,
                "response_type": "code",
                "scope": "https://www.googleapis.com/auth/drive.readonly",
                "access_type": "offline",
                "prompt": "consent",
                "state": state
            }
            query_string = "&".join([f"{k}={v}" for k, v in params.items()])
            return f"{GOOGLE_AUTH_URL}?{query_string}"
        
        elif provider == "gmail":
            params = {
                "client_id": GOOGLE_CLIENT_ID,
                "redirect_uri": f"{base_redirect_uri}/gmail",
                "response_type": "code",
                "scope": "https://www.googleapis.com/auth/gmail.readonly https://www.googleapis.com/auth/gmail.send",
                "access_type": "offline",
                "prompt": "consent",
                "state": state
            }
            query_string = "&".join([f"{k}={v}" for k, v in params.items()])
            return f"{GOOGLE_AUTH_URL}?{query_string}"
        
        elif provider == "calendar":
            params = {
                "client_id": GOOGLE_CLIENT_ID,
                "redirect_uri": f"{base_redirect_uri}/calendar",
                "response_type": "code",
                "scope": "https://www.googleapis.com/auth/calendar.readonly",
                "access_type": "offline",
                "prompt": "consent",
                "state": state
            }
            query_string = "&".join([f"{k}={v}" for k, v in params.items()])
            return f"{GOOGLE_AUTH_URL}?{query_string}"
        
        elif provider == "notion":
            from urllib.parse import urlencode
            params = {
                "client_id": NOTION_CLIENT_ID,
                "redirect_uri": f"{base_redirect_uri}/notion",
                "response_type": "code",
                "owner": "user",
                "state": state
            }
            query_string = urlencode(params)
            return f"{NOTION_AUTH_URL}?{query_string}"
        
        elif provider == "slack":
            params = {
                "client_id": SLACK_CLIENT_ID,
                "redirect_uri": f"{base_redirect_uri}/slack",
                "scope": "channels:history,channels:read,groups:history,groups:read,im:history,im:read,mpim:history,mpim:read,search:read.files",
                "state": state
            }
            query_string = "&".join([f"{k}={v}" for k, v in params.items()])
            return f"{SLACK_AUTH_URL}?{query_string}"
        
        elif provider == "discord":
            params = {
                "client_id": DISCORD_CLIENT_ID,
                "redirect_uri": f"{base_redirect_uri}/discord",
                "response_type": "code",
                "scope": "identify guilds messages.read",
                "state": state
            }
            query_string = "&".join([f"{k}={v}" for k, v in params.items()])
            return f"{DISCORD_AUTH_URL}?{query_string}"
        
        elif provider == "meet":
            # Google Meet uses Google Calendar API with additional scopes
            params = {
                "client_id": GOOGLE_CLIENT_ID,
                "redirect_uri": f"{base_redirect_uri}/meet",
                "response_type": "code",
                "scope": "https://www.googleapis.com/auth/calendar https://www.googleapis.com/auth/calendar.events",
                "access_type": "offline",
                "prompt": "consent",
                "state": state
            }
            query_string = "&".join([f"{k}={v}" for k, v in params.items()])
            return f"{GOOGLE_AUTH_URL}?{query_string}"
        
        elif provider == "github":
            params = {
                "client_id": GITHUB_CLIENT_ID,
                "redirect_uri": f"{base_redirect_uri}/github",
                "scope": "repo user",
                "state": state
            }
            query_string = "&".join([f"{k}={v}" for k, v in params.items()])
            return f"{GITHUB_AUTH_URL}?{query_string}"
        
        else:
            raise ValueError(f"Unsupported provider: {provider}")

    @staticmethod
    async def handle_integration_callback(provider: str, code: str, state: str, db: Session) -> Dict:
        """Handle OAuth callback and store tokens"""
        # Verify state token
        if state not in _oauth_states:
            raise ValueError("Invalid OAuth state")
        
        user_id = _oauth_states.pop(state)
        base_redirect_uri = "http://localhost:8000/api/integrations/callback"
        
        if provider in ["drive", "gmail", "calendar", "meet"]:
            # Map provider to correct redirect URI suffix
            provider_suffix = "google_drive" if provider == "drive" else provider
            redirect_uri = f"{base_redirect_uri}/{provider_suffix}"
            print(f"[OAUTH] Token exchange redirect URI for {provider}: {redirect_uri}")
            
            # Google OAuth token exchange
            async with httpx.AsyncClient() as client:
                token_response = await client.post(
                    GOOGLE_TOKEN_URL,
                    data={
                        "code": code,
                        "client_id": GOOGLE_CLIENT_ID,
                        "client_secret": GOOGLE_CLIENT_SECRET,
                        "redirect_uri": redirect_uri,
                        "grant_type": "authorization_code"
                    }
                )
                
                if token_response.status_code != 200:
                    raise ValueError(f"Failed to exchange code for token: {token_response.text}")
                
                token_data = token_response.json()
                
                # Determine scope based on provider
                if provider == "drive":
                    scope = "https://www.googleapis.com/auth/drive.readonly"
                elif provider == "gmail":
                    scope = "https://www.googleapis.com/auth/gmail.readonly https://www.googleapis.com/auth/gmail.send"
                elif provider == "meet":
                    scope = "https://www.googleapis.com/auth/calendar https://www.googleapis.com/auth/calendar.events"
                else:  # calendar
                    scope = "https://www.googleapis.com/auth/calendar.readonly"
                
                # Store tokens
                IntegrationService.store_oauth_tokens(
                    db=db,
                    user_id=user_id,
                    provider=provider,
                    tokens={
                        "access_token": token_data.get("access_token"),
                        "refresh_token": token_data.get("refresh_token"),
                        "scope": scope,
                        "expires_in": token_data.get("expires_in", 3600)
                    }
                )
                
                return {"success": True, "provider": provider}
        
        elif provider == "notion":
            # Notion OAuth token exchange
            async with httpx.AsyncClient() as client:
                token_response = await client.post(
                    NOTION_TOKEN_URL,
                    auth=(NOTION_CLIENT_ID, NOTION_CLIENT_SECRET),
                    json={
                        "grant_type": "authorization_code",
                        "code": code,
                        "redirect_uri": f"{base_redirect_uri}/notion"
                    }
                )
                
                if token_response.status_code != 200:
                    raise ValueError(f"Failed to exchange code for token: {token_response.text}")
                
                token_data = token_response.json()
                
                # Store tokens
                IntegrationService.store_oauth_tokens(
                    db=db,
                    user_id=user_id,
                    provider=provider,
                    tokens={
                        "access_token": token_data.get("access_token"),
                        "refresh_token": None,  # Notion tokens don't expire
                        "scope": "read",
                        "expires_in": None
                    }
                )
                
                return {"success": True, "provider": provider}
        
        elif provider == "slack":
            # Slack OAuth token exchange
            async with httpx.AsyncClient() as client:
                token_response = await client.post(
                    SLACK_TOKEN_URL,
                    data={
                        "code": code,
                        "client_id": SLACK_CLIENT_ID,
                        "client_secret": SLACK_CLIENT_SECRET,
                        "redirect_uri": f"{base_redirect_uri}/slack"
                    }
                )
                
                if token_response.status_code != 200:
                    raise ValueError(f"Failed to exchange code for token: {token_response.text}")
                
                token_data = token_response.json()
                
                if not token_data.get("ok"):
                    raise ValueError(f"Slack OAuth error: {token_data.get('error')}")
                
                # Store tokens
                IntegrationService.store_oauth_tokens(
                    db=db,
                    user_id=user_id,
                    provider=provider,
                    tokens={
                        "access_token": token_data.get("access_token"),
                        "refresh_token": token_data.get("refresh_token"),
                        "scope": token_data.get("scope"),
                        "expires_in": None  # Slack tokens don't expire by default
                    }
                )
                
                return {"success": True, "provider": provider}
        
        elif provider == "discord":
            # Discord OAuth token exchange
            async with httpx.AsyncClient() as client:
                token_response = await client.post(
                    DISCORD_TOKEN_URL,
                    data={
                        "client_id": DISCORD_CLIENT_ID,
                        "client_secret": DISCORD_CLIENT_SECRET,
                        "grant_type": "authorization_code",
                        "code": code,
                        "redirect_uri": f"{base_redirect_uri}/discord"
                    },
                    headers={"Content-Type": "application/x-www-form-urlencoded"}
                )
                
                if token_response.status_code != 200:
                    raise ValueError(f"Failed to exchange code for token: {token_response.text}")
                
                token_data = token_response.json()
                
                # Store tokens
                IntegrationService.store_oauth_tokens(
                    db=db,
                    user_id=user_id,
                    provider=provider,
                    tokens={
                        "access_token": token_data.get("access_token"),
                        "refresh_token": token_data.get("refresh_token"),
                        "scope": token_data.get("scope"),
                        "expires_in": token_data.get("expires_in", 604800)  # Discord tokens expire in 7 days
                    }
                )
                
                return {"success": True, "provider": provider}
        
        elif provider == "github":
            # GitHub OAuth token exchange
            async with httpx.AsyncClient() as client:
                token_response = await client.post(
                    GITHUB_TOKEN_URL,
                    data={
                        "client_id": GITHUB_CLIENT_ID,
                        "client_secret": GITHUB_CLIENT_SECRET,
                        "code": code,
                        "redirect_uri": f"{base_redirect_uri}/github"
                    },
                    headers={"Accept": "application/json"}
                )
                
                print(f"[GITHUB] Token response status: {token_response.status_code}")
                print(f"[GITHUB] Token response: {token_response.text}")
                
                if token_response.status_code != 200:
                    raise ValueError(f"Failed to exchange code for token: {token_response.text}")
                
                token_data = token_response.json()
                
                # Check for error in response
                if "error" in token_data:
                    raise ValueError(f"GitHub OAuth error: {token_data.get('error_description', token_data.get('error'))}")
                
                # Store tokens
                IntegrationService.store_oauth_tokens(
                    db=db,
                    user_id=user_id,
                    provider=provider,
                    tokens={
                        "access_token": token_data.get("access_token"),
                        "refresh_token": token_data.get("refresh_token"),
                        "scope": token_data.get("scope", ""),
                        "expires_in": None  # GitHub tokens don't expire
                    }
                )
                
                return {"success": True, "provider": provider}
        
        else:
            raise ValueError(f"Unsupported provider: {provider}")

    @staticmethod
    def store_oauth_tokens(db: Session, user_id: int, provider: str, tokens: dict):
        """Store OAuth tokens for a provider"""
        access_token = tokens.get("access_token")
        refresh_token = tokens.get("refresh_token") or ""
        scope = tokens.get("scope", "")
        expires_in = tokens.get("expires_in")
        
        # Calculate expiration time
        if expires_in:
            expires_at = datetime.utcnow() + timedelta(seconds=expires_in)
        else:
            # For tokens that don't expire, set far future date
            expires_at = datetime.utcnow() + timedelta(days=365 * 10)
        
        # Check if integration already exists
        existing = db.query(Integration).filter(
            Integration.user_id == user_id,
            Integration.provider == provider
        ).first()
        
        if existing:
            # Update existing integration
            existing.access_token = access_token
            existing.refresh_token = refresh_token
            existing.scope = scope
            existing.expires_at = expires_at
        else:
            # Create new integration
            integration = Integration(
                user_id=user_id,
                provider=provider,
                access_token=access_token,
                refresh_token=refresh_token,
                scope=scope,
                expires_at=expires_at
            )
            db.add(integration)
        
        db.commit()

    @staticmethod
    async def refresh_token(db: Session, integration: Integration) -> str:
        """Refresh OAuth token and return new access token"""
        if not integration.refresh_token:
            raise ValueError("No refresh token available")
        
        provider = integration.provider
        
        if provider in ["drive", "gmail", "calendar", "meet"]:
            # Google token refresh
            async with httpx.AsyncClient() as client:
                token_response = await client.post(
                    GOOGLE_TOKEN_URL,
                    data={
                        "client_id": GOOGLE_CLIENT_ID,
                        "client_secret": GOOGLE_CLIENT_SECRET,
                        "refresh_token": integration.refresh_token,
                        "grant_type": "refresh_token"
                    }
                )
                
                if token_response.status_code != 200:
                    raise ValueError(f"Failed to refresh token: {token_response.text}")
                
                token_data = token_response.json()
                new_access_token = token_data.get("access_token")
                expires_in = token_data.get("expires_in", 3600)
                
                # Update integration with new token
                integration.access_token = new_access_token
                integration.expires_at = datetime.utcnow() + timedelta(seconds=expires_in)
                db.commit()
                
                return new_access_token
        
        elif provider == "slack":
            # Slack token refresh (if refresh token is available)
            async with httpx.AsyncClient() as client:
                token_response = await client.post(
                    SLACK_TOKEN_URL,
                    data={
                        "client_id": SLACK_CLIENT_ID,
                        "client_secret": SLACK_CLIENT_SECRET,
                        "refresh_token": integration.refresh_token,
                        "grant_type": "refresh_token"
                    }
                )
                
                if token_response.status_code != 200:
                    raise ValueError(f"Failed to refresh token: {token_response.text}")
                
                token_data = token_response.json()
                
                if not token_data.get("ok"):
                    raise ValueError(f"Slack token refresh error: {token_data.get('error')}")
                
                new_access_token = token_data.get("access_token")
                
                # Update integration with new token
                integration.access_token = new_access_token
                db.commit()
                
                return new_access_token
        
        elif provider == "discord":
            # Discord token refresh
            async with httpx.AsyncClient() as client:
                token_response = await client.post(
                    DISCORD_TOKEN_URL,
                    data={
                        "client_id": DISCORD_CLIENT_ID,
                        "client_secret": DISCORD_CLIENT_SECRET,
                        "grant_type": "refresh_token",
                        "refresh_token": integration.refresh_token
                    },
                    headers={"Content-Type": "application/x-www-form-urlencoded"}
                )
                
                if token_response.status_code != 200:
                    raise ValueError(f"Failed to refresh token: {token_response.text}")
                
                token_data = token_response.json()
                new_access_token = token_data.get("access_token")
                expires_in = token_data.get("expires_in", 604800)
                
                # Update integration with new token
                integration.access_token = new_access_token
                integration.expires_at = datetime.utcnow() + timedelta(seconds=expires_in)
                db.commit()
                
                return new_access_token
        
        else:
            raise ValueError(f"Token refresh not supported for provider: {provider}")

    @staticmethod
    def revoke_integration(db: Session, integration_id: int):
        """Revoke an integration"""
        integration = db.query(Integration).filter(Integration.id == integration_id).first()
        if integration:
            db.delete(integration)
            db.commit()


def refresh_google_token(db: Session, integration: Integration) -> str:
    """
    Synchronous wrapper for refreshing Google OAuth tokens.
    Used by tools that need to refresh expired tokens.
    """
    import asyncio
    
    # Create event loop if needed
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    
    # Run async refresh
    return loop.run_until_complete(IntegrationService.refresh_token(db, integration))
