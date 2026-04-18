# Google OAuth Setup Guide

## Current Issue
The error "invalid_client - The provided client secret is invalid" means the Google OAuth credentials in your `.env` file are incorrect or expired.

## Quick Fix: Use Dev Login
**You can bypass Google OAuth entirely and test the app using the Dev Login button!**

On the login page (http://localhost:5173/login), click the **"🚀 Dev Login (Skip OAuth)"** button. This will:
- Create a test user automatically
- Log you in without requiring Google OAuth
- Let you explore the full application

## To Fix Google OAuth (Optional)

If you want to set up real Google OAuth, follow these steps:

### 1. Go to Google Cloud Console
Visit: https://console.cloud.google.com/apis/credentials

### 2. Find Your OAuth 2.0 Client
- Select your project (or create a new one)
- Go to "APIs & Services" → "Credentials"
- Find your OAuth 2.0 Client ID in the list

### 3. Get Your Credentials
Click on your OAuth client to view details. You'll see:
- **Client ID**: A long string ending in `.apps.googleusercontent.com`
- **Client Secret**: A shorter string starting with `GOCSPX-`

### 4. Update Your .env File
Open `backend/.env` and update these lines:

```bash
# Google OAuth
GOOGLE_CLIENT_ID=YOUR_CLIENT_ID_HERE.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=GOCSPX-YOUR_CLIENT_SECRET_HERE
GOOGLE_REDIRECT_URI=http://localhost:8000/auth/google/callback
```

### 5. Configure Authorized Redirect URIs
In the Google Cloud Console, make sure these redirect URIs are added:
- `http://localhost:8000/auth/google/callback`
- `http://localhost:5173/login`

### 6. Enable Required APIs
Make sure these APIs are enabled in your Google Cloud project:
- Google+ API (for user info)
- Gmail API (for email search)
- Google Drive API (for file search)
- Google Calendar API (for calendar events)

### 7. Restart the Backend
After updating `.env`, restart the backend server:
```bash
# Stop the current server (Ctrl+C)
# Then restart:
cd backend
python -m uvicorn app.main:app --reload
```

## Current .env Variables

Your `.env` file should have these Google OAuth variables:

```bash
GOOGLE_CLIENT_ID=your-client-id.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=GOCSPX-your-client-secret
GOOGLE_REDIRECT_URI=http://localhost:8000/auth/google/callback
```

## Testing Without Google OAuth

The **Dev Login** feature is perfect for:
- Testing the application without OAuth setup
- Development and debugging
- Demonstrating features without real integrations

**Note**: When using Dev Login, the integration tools (Gmail, Drive, Calendar) won't work because they require real OAuth tokens. But you can still:
- Explore the UI
- Test the chat interface
- See the suggestion chips
- View the integrations panel
- Test conversation history

## Other OAuth Providers

The app also supports:
- **Notion**: Requires `NOTION_CLIENT_ID` and `NOTION_CLIENT_SECRET`
- **Slack**: Requires `SLACK_CLIENT_ID` and `SLACK_CLIENT_SECRET`

These are optional and can be left empty for testing.
