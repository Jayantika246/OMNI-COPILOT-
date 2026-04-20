"""
DiscordSearchTool - LangChain tool for searching Discord messages and channels.
"""
import httpx
from typing import Any, Type, List, Dict
from datetime import datetime
from langchain_core.tools import BaseTool
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from app.models.integration import Integration


class DiscordSearchInput(BaseModel):
    """Input schema for Discord search."""
    query: str = Field(description="Search query for Discord messages or channels")


class DiscordSearchTool(BaseTool):
    """Tool for searching Discord messages and listing channels."""
    
    name: str = "discord_search"
    description: str = """Search Discord for messages, channels, and server information. Use this tool to:
    - Show Discord profile and username
    - List Discord servers (guilds)
    - List channels in a server
    - Show Discord friends
    - Show direct messages
    - Check friend requests
    - Get Discord status
    Examples: 'show my Discord profile', 'who are my Discord friends', 'show my Discord DMs', 'do I have friend requests'"""
    args_schema: Type[BaseModel] = DiscordSearchInput
    
    # Custom fields
    db: Any = Field(default=None, exclude=True)
    user_id: int = Field(default=0, exclude=True)
    
    class Config:
        arbitrary_types_allowed = True
    
    def __init__(self, db: Session, user_id: int, **kwargs):
        """Initialize the Discord search tool."""
        super().__init__(**kwargs)
        object.__setattr__(self, 'db', db)
        object.__setattr__(self, 'user_id', user_id)
    
    def _run(self, query: str) -> str:
        """Execute Discord search synchronously."""
        import asyncio
        return asyncio.run(self._arun(query))
    
    async def _arun(self, query: str) -> str:
        """Execute Discord search asynchronously."""
        try:
            # Fetch Discord OAuth token from database
            integration = self.db.query(Integration).filter(
                Integration.user_id == self.user_id,
                Integration.provider == "discord"
            ).first()
            
            if not integration:
                return "Discord integration not connected. Please connect Discord first."
            
            # Check if token is expired and refresh if needed
            access_token = integration.access_token
            if integration.expires_at and integration.expires_at < datetime.utcnow():
                from app.services.integration_service import IntegrationService
                access_token = await IntegrationService.refresh_token(self.db, integration)
            
            # Determine what the user is asking for
            query_lower = query.lower()
            
            # Check for friends queries
            if any(word in query_lower for word in ['friend', 'contact']):
                return await self._get_friends(access_token)
            
            # Check for DM/message queries
            elif any(word in query_lower for word in ['dm', 'direct message', 'conversation', 'messaged']):
                return await self._get_dms(access_token)
            
            # Check for friend request queries
            elif any(word in query_lower for word in ['request', 'pending']):
                return await self._get_friend_requests(access_token)
            
            # Check for status queries
            elif any(word in query_lower for word in ['status', 'online', 'connection']):
                return await self._get_user_info(access_token)
            
            # Check for username/profile queries
            elif any(word in query_lower for word in ['username', 'profile', 'who am i', 'my discord', 'discord info', 'discord account']):
                return await self._get_user_info(access_token)
            
            # List guilds (servers)
            elif any(word in query_lower for word in ['server', 'guild']):
                return await self._list_guilds(access_token)
            
            # List channels
            elif 'channel' in query_lower:
                return await self._list_channels(access_token)
            
            # Default: return user info for any Discord query
            else:
                return await self._get_user_info(access_token)
                
        except Exception as e:
            return f"Error accessing Discord: {str(e)}"
    
    async def _get_user_info(self, access_token: str) -> str:
        """Get current user information."""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                "https://discord.com/api/v10/users/@me",
                headers={"Authorization": f"Bearer {access_token}"},
                timeout=30.0
            )
            
            if response.status_code != 200:
                return f"Failed to get Discord user info: {response.status_code}"
            
            user_data = response.json()
            username = user_data.get("username", "Unknown")
            discriminator = user_data.get("discriminator", "0000")
            user_id = user_data.get("id", "Unknown")
            avatar = user_data.get("avatar")
            
            self._discord_metadata = [{
                "type": "user_info",
                "username": username,
                "discriminator": discriminator,
                "user_id": user_id
            }]
            
            result = f"🎮 **Discord Profile**\n\n"
            result += f"**Username:** {username}#{discriminator}\n"
            result += f"**User ID:** {user_id}\n"
            result += f"**Status:** ✅ Connected\n\n"
            
            # Try to get guilds count
            try:
                guilds_response = await client.get(
                    "https://discord.com/api/v10/users/@me/guilds",
                    headers={"Authorization": f"Bearer {access_token}"},
                    timeout=30.0
                )
                if guilds_response.status_code == 200:
                    guilds = guilds_response.json()
                    result += f"**Servers:** {len(guilds)}\n"
                    if guilds:
                        result += f"\n📋 You're in {len(guilds)} Discord server(s)"
                    else:
                        result += f"\n💡 You're not in any servers yet. Join a server to see more features!"
            except:
                pass
            
            return result
    
    async def _list_guilds(self, access_token: str) -> str:
        """List user's Discord guilds (servers)."""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                "https://discord.com/api/v10/users/@me/guilds",
                headers={"Authorization": f"Bearer {access_token}"},
                timeout=30.0
            )
            
            if response.status_code != 200:
                return f"Failed to get Discord servers: {response.status_code}"
            
            guilds = response.json()
            
            if not guilds:
                return "You are not a member of any Discord servers."
            
            self._discord_metadata = []
            result = f"Found {len(guilds)} Discord server(s):\n\n"
            
            for guild in guilds[:10]:  # Limit to 10 servers
                guild_name = guild.get("name", "Unknown")
                guild_id = guild.get("id", "Unknown")
                
                result += f"🎮 **{guild_name}**\n"
                result += f"   Server ID: {guild_id}\n\n"
                
                self._discord_metadata.append({
                    "type": "guild",
                    "name": guild_name,
                    "id": guild_id
                })
            
            return result
    
    async def _list_channels(self, access_token: str) -> str:
        """List channels from user's guilds."""
        # First get guilds
        async with httpx.AsyncClient() as client:
            guilds_response = await client.get(
                "https://discord.com/api/v10/users/@me/guilds",
                headers={"Authorization": f"Bearer {access_token}"},
                timeout=30.0
            )
            
            if guilds_response.status_code != 200:
                return f"Failed to get Discord servers: {guilds_response.status_code}"
            
            guilds = guilds_response.json()
            
            if not guilds:
                return "You are not a member of any Discord servers."
            
            # Get channels from first guild
            first_guild = guilds[0]
            guild_name = first_guild.get("name", "Unknown")
            guild_id = first_guild.get("id")
            
            # Note: Getting channels requires bot token or different permissions
            # With user OAuth, we can only list guilds
            return f"📋 To list channels, you need to specify a server.\n\nYour servers:\n" + await self._list_guilds(access_token)
    
    async def _get_friends(self, access_token: str) -> str:
        """Get user's Discord friends (relationships)."""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                "https://discord.com/api/v10/users/@me/relationships",
                headers={"Authorization": f"Bearer {access_token}"},
                timeout=30.0
            )
            
            if response.status_code != 200:
                # Relationships endpoint might not be available with current scopes
                return "👥 **Discord Friends**\n\n⚠️ Unable to access friends list. This requires additional Discord permissions.\n\n💡 Note: Discord's user OAuth has limited access to relationships. You can see your friends in the Discord app."
            
            relationships = response.json()
            friends = [r for r in relationships if r.get("type") == 1]  # Type 1 = friend
            
            if not friends:
                return "👥 **Discord Friends**\n\nYou don't have any friends added yet.\n\n💡 Add friends in Discord to see them here!"
            
            self._discord_metadata = []
            result = f"👥 **Discord Friends** ({len(friends)})\n\n"
            
            for friend in friends[:20]:  # Limit to 20 friends
                user = friend.get("user", {})
                username = user.get("username", "Unknown")
                discriminator = user.get("discriminator", "0000")
                user_id = user.get("id", "Unknown")
                
                result += f"• {username}#{discriminator}\n"
                
                self._discord_metadata.append({
                    "type": "friend",
                    "username": username,
                    "discriminator": discriminator,
                    "user_id": user_id
                })
            
            return result
    
    async def _get_dms(self, access_token: str) -> str:
        """Get user's Discord DM channels."""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                "https://discord.com/api/v10/users/@me/channels",
                headers={"Authorization": f"Bearer {access_token}"},
                timeout=30.0
            )
            
            if response.status_code != 200:
                return f"💬 **Direct Messages**\n\n⚠️ Unable to access DMs: {response.status_code}\n\n💡 This requires additional Discord permissions."
            
            channels = response.json()
            dm_channels = [c for c in channels if c.get("type") in [1, 3]]  # Type 1 = DM, Type 3 = Group DM
            
            if not dm_channels:
                return "💬 **Direct Messages**\n\nYou don't have any recent DM conversations.\n\n💡 Start a conversation in Discord to see it here!"
            
            self._discord_metadata = []
            result = f"💬 **Direct Messages** ({len(dm_channels)})\n\n"
            
            for channel in dm_channels[:20]:  # Limit to 20 DMs
                recipients = channel.get("recipients", [])
                if recipients:
                    recipient = recipients[0]
                    username = recipient.get("username", "Unknown")
                    discriminator = recipient.get("discriminator", "0000")
                    
                    result += f"• {username}#{discriminator}\n"
                    
                    self._discord_metadata.append({
                        "type": "dm",
                        "username": username,
                        "discriminator": discriminator,
                        "channel_id": channel.get("id")
                    })
            
            return result
    
    async def _get_friend_requests(self, access_token: str) -> str:
        """Get pending friend requests."""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                "https://discord.com/api/v10/users/@me/relationships",
                headers={"Authorization": f"Bearer {access_token}"},
                timeout=30.0
            )
            
            if response.status_code != 200:
                return "📬 **Friend Requests**\n\n⚠️ Unable to access friend requests. This requires additional Discord permissions."
            
            relationships = response.json()
            # Type 3 = incoming request, Type 4 = outgoing request
            incoming = [r for r in relationships if r.get("type") == 3]
            outgoing = [r for r in relationships if r.get("type") == 4]
            
            result = "📬 **Friend Requests**\n\n"
            
            if incoming:
                result += f"**Incoming ({len(incoming)}):**\n"
                for req in incoming[:10]:
                    user = req.get("user", {})
                    username = user.get("username", "Unknown")
                    discriminator = user.get("discriminator", "0000")
                    result += f"• {username}#{discriminator}\n"
                result += "\n"
            
            if outgoing:
                result += f"**Sent ({len(outgoing)}):**\n"
                for req in outgoing[:10]:
                    user = req.get("user", {})
                    username = user.get("username", "Unknown")
                    discriminator = user.get("discriminator", "0000")
                    result += f"• {username}#{discriminator}\n"
            
            if not incoming and not outgoing:
                result += "No pending friend requests.\n\n💡 Send friend requests in Discord to see them here!"
            
            return result
    
    def get_sources(self) -> List[Dict[str, str]]:
        """Extract source metadata for display in UI."""
        sources = []
        for item in getattr(self, '_discord_metadata', []):
            if item.get("type") == "guild":
                sources.append({
                    "tool": "discord",
                    "type": "server",
                    "title": item["name"],
                    "subtitle": f"Server ID: {item['id']}",
                    "url": f"https://discord.com/channels/{item['id']}",
                    "metadata": item,
                    "status": "success"
                })
            elif item.get("type") == "user_info":
                sources.append({
                    "tool": "discord",
                    "type": "user",
                    "title": f"{item['username']}#{item['discriminator']}",
                    "subtitle": f"User ID: {item['user_id']}",
                    "url": "https://discord.com/app",
                    "metadata": item,
                    "status": "success"
                })
        return sources
