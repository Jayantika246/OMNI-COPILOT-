# Discord & Google Meet Integration Setup ✅

## What's Been Added

Discord and Google Meet OAuth integrations are now fully configured in the backend!

## Discord Integration

### OAuth Configuration
- **Auth URL:** `https://discord.com/api/oauth2/authorize`
- **Token URL:** `https://discord.com/api/oauth2/token`
- **Scopes:** `identify guilds messages.read`
- **Token Expiry:** 7 days (with refresh token support)

### Environment Variables
Already configured in `.env`:
```
DISCORD_CLIENT_ID=1495123418536743042
DISCORD_CLIENT_SECRET=GZaT3hQl8pHhFHdWPfkNQ4XMufZlTLpT
```

### Discord Developer Portal Setup
1. Go to https://discord.com/developers/applications
2. Select your application (ID: 1495123418536743042)
3. Go to OAuth2 → Redirects
4. Add redirect URI: `http://localhost:8000/api/integrations/callback/discord`
5. Save changes

### What Users Can Do
- Connect their Discord account
- Search Discord messages and servers (when tool is implemented)
- Access guild information

## Google Meet Integration

### OAuth Configuration
- **Auth URL:** `https://accounts.google.com/o/oauth2/v2/auth`
- **Token URL:** `https://oauth2.googleapis.com/token`
- **Scopes:** 
  - `https://www.googleapis.com/auth/calendar`
  - `https://www.googleapis.com/auth/calendar.events`
- **Uses:** Same Google OAuth credentials as Drive/Gmail/Calendar

### Google Cloud Console Setup
1. Go to https://console.cloud.google.com
2. Select your project
3. Go to APIs & Services → Credentials
4. Edit your OAuth 2.0 Client ID
5. Add redirect URI: `http://localhost:8000/api/integrations/callback/meet`
6. Go to APIs & Services → Library
7. Enable "Google Calendar API" (if not already enabled)
8. Save changes

### What Users Can Do
- Schedule Google Meet calls
- Create calendar events with Meet links
- Manage meeting invitations

## Backend Changes Made

### integration_service.py
Added support for:
1. **Discord OAuth Flow**
   - `initiate_integration_oauth()` - Generates Discord OAuth URL
   - `handle_integration_callback()` - Handles Discord callback
   - Token refresh support for Discord

2. **Google Meet OAuth Flow**
   - Uses Google OAuth with Calendar API scopes
   - `initiate_integration_oauth()` - Generates Meet OAuth URL
   - `handle_integration_callback()` - Handles Meet callback
   - Token refresh support (same as other Google services)

### Environment Variables
```python
DISCORD_CLIENT_ID = os.getenv("DISCORD_CLIENT_ID")
DISCORD_CLIENT_SECRET = os.getenv("DISCORD_CLIENT_SECRET")
DISCORD_AUTH_URL = "https://discord.com/api/oauth2/authorize"
DISCORD_TOKEN_URL = "https://discord.com/api/oauth2/token"
```

## Testing

### Test Discord Connection
1. Start the backend server
2. Go to http://localhost:5173/onboarding
3. Click "Connect" on Discord card
4. Authorize the app on Discord
5. You should be redirected back with success

### Test Google Meet Connection
1. Start the backend server
2. Go to http://localhost:5173/onboarding
3. Click "Connect" on Google Meet card
4. Authorize the app on Google (approve Calendar permissions)
5. You should be redirected back with success

## Redirect URIs Summary

Make sure these are configured in your OAuth apps:

### Discord
```
http://localhost:8000/api/integrations/callback/discord
```

### Google (add to existing OAuth client)
```
http://localhost:8000/api/integrations/callback/meet
```

## Next Steps

### For Discord
Create Discord search/messaging tools:
- `backend/app/tools/discord_search_tool.py` - Search Discord messages
- `backend/app/tools/discord_send_tool.py` - Send Discord messages

### For Google Meet
Create Google Meet scheduling tools:
- `backend/app/tools/meet_schedule_tool.py` - Schedule Meet calls
- `backend/app/tools/meet_manage_tool.py` - Manage meetings

## Status: READY ✅

Both Discord and Google Meet OAuth flows are fully implemented and ready to use. Just configure the redirect URIs in the respective developer portals and you're good to go!

## Troubleshooting

### "Failed to connect integration"
- Check that redirect URIs are correctly configured
- Verify client ID and secret in .env
- Check backend logs for detailed error messages

### Discord: "Invalid OAuth2 redirect_uri"
- Add `http://localhost:8000/api/integrations/callback/discord` to Discord app redirects

### Google Meet: "redirect_uri_mismatch"
- Add `http://localhost:8000/api/integrations/callback/meet` to Google OAuth client

### Token Refresh Issues
- Discord tokens expire after 7 days - refresh is automatic
- Google tokens expire after 1 hour - refresh is automatic
- Check that refresh tokens are being stored correctly
