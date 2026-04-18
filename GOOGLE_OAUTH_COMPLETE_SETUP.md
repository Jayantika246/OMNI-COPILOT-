# Complete Google OAuth Setup Guide

## Current Status

**Your current credentials in `.env`:**
- `GOOGLE_CLIENT_ID`: `788308609912-2hj05ni90da7ttrkav1lo25m8t5t7ub5.apps.googleusercontent.com`
- `GOOGLE_CLIENT_SECRET`: `GOCSPX-njcyTU1_yzLoVMccpfexsZq8Bi2`

⚠️ **These appear to be REAL credentials** (not placeholders). However, you need to verify they're configured correctly in Google Cloud Console.

## Step-by-Step Setup

### Step 1: Access Google Cloud Console

1. Go to https://console.cloud.google.com/
2. Sign in with your Google account
3. Select or create a project for Omni Copilot

### Step 2: Enable Required APIs

1. Go to **APIs & Services** → **Library**
2. Enable these APIs:
   - **Google+ API** (for user profile)
   - **Gmail API** (for email search)
   - **Google Drive API** (for file search)
   - **Google Calendar API** (for calendar events)

### Step 3: Configure OAuth Consent Screen

1. Go to **APIs & Services** → **OAuth consent screen**
2. Choose **External** user type (unless you have a Google Workspace)
3. Fill in the required fields:
   - **App name**: Omni Copilot
   - **User support email**: Your email
   - **Developer contact**: Your email
4. Click **Save and Continue**
5. Add scopes:
   - `openid`
   - `email`
   - `profile`
   - `https://www.googleapis.com/auth/gmail.readonly`
   - `https://www.googleapis.com/auth/drive.readonly`
   - `https://www.googleapis.com/auth/calendar.readonly`
6. Click **Save and Continue**
7. Add test users (your email address)
8. Click **Save and Continue**

### Step 4: Create OAuth 2.0 Credentials

1. Go to **APIs & Services** → **Credentials**
2. Click **Create Credentials** → **OAuth client ID**
3. Choose **Web application**
4. Name it: "Omni Copilot Web Client"
5. Add **Authorized JavaScript origins**:
   ```
   http://localhost:5173
   http://localhost:8000
   ```
6. Add **Authorized redirect URIs** (CRITICAL - add ALL of these):
   ```
   http://localhost:8000/auth/google/callback
   http://localhost:8000/api/integrations/callback/gmail
   http://localhost:8000/api/integrations/callback/drive
   http://localhost:8000/api/integrations/callback/calendar
   ```
7. Click **Create**
8. Copy the **Client ID** and **Client Secret**

### Step 5: Update Your `.env` File

Replace the values in `backend/.env`:

```bash
# Google OAuth
GOOGLE_CLIENT_ID=YOUR_CLIENT_ID_HERE
GOOGLE_CLIENT_SECRET=YOUR_CLIENT_SECRET_HERE
GOOGLE_REDIRECT_URI=http://localhost:8000/auth/google/callback
```

### Step 6: Restart the Backend

```bash
# Stop the current backend (Ctrl+C in the terminal)
cd backend
python -m uvicorn app.main:app --reload
```

Look for this in the logs:
```
INFO:     Uvicorn running on http://localhost:8000
```

### Step 7: Test the Login Flow

1. Open http://localhost:5173
2. Click **"Sign in with Google"**
3. You should be redirected to Google's login page
4. Sign in with your Google account
5. Grant permissions
6. You should be redirected back to the app

## Troubleshooting

### Error: "redirect_uri_mismatch"

**Problem:** The redirect URI doesn't match what's configured in Google Cloud Console.

**Fix:**
1. Go to Google Cloud Console → Credentials
2. Edit your OAuth client
3. Make sure ALL these URIs are added:
   - `http://localhost:8000/auth/google/callback`
   - `http://localhost:8000/api/integrations/callback/gmail`
   - `http://localhost:8000/api/integrations/callback/drive`
   - `http://localhost:8000/api/integrations/callback/calendar`

### Error: "access_denied"

**Problem:** User denied permissions or app is not verified.

**Fix:**
1. Make sure you added yourself as a test user in OAuth consent screen
2. Try again and click "Allow" on all permission requests

### Error: "invalid_client"

**Problem:** Client ID or Secret is incorrect.

**Fix:**
1. Double-check the values in `.env`
2. Make sure there are no extra spaces or quotes
3. Restart the backend after changing `.env`

### Error: "API not enabled"

**Problem:** Required Google APIs are not enabled.

**Fix:**
1. Go to Google Cloud Console → APIs & Services → Library
2. Enable Gmail API, Drive API, and Calendar API
3. Wait a few minutes for changes to propagate

## Testing the Complete Flow

### 1. Test Login
```bash
# Open browser
http://localhost:5173

# Click "Sign in with Google"
# Should redirect to Google login
# After login, should redirect back to app
```

### 2. Test Gmail Integration
```bash
# After login, go to onboarding
http://localhost:5173/onboarding

# Click "Connect" on Gmail card
# Should redirect to Google permissions
# Grant Gmail read access
# Should redirect back to onboarding
```

### 3. Test Chat with Gmail
```bash
# Go to workspace
http://localhost:5173/workspace

# Send a message: "Find emails from last week"
# Should see Gmail results in the response
```

## Verification Checklist

- [ ] Google Cloud project created
- [ ] Gmail API enabled
- [ ] Drive API enabled
- [ ] Calendar API enabled
- [ ] OAuth consent screen configured
- [ ] Test users added
- [ ] OAuth client created
- [ ] All 4 redirect URIs added
- [ ] Client ID copied to `.env`
- [ ] Client Secret copied to `.env`
- [ ] Backend restarted
- [ ] Login works
- [ ] Gmail integration connects
- [ ] Chat returns Gmail results

## Production Deployment

For production, you'll need to:

1. **Verify your app** with Google (required for >100 users)
2. **Use HTTPS** for all redirect URIs
3. **Update redirect URIs** to your production domain
4. **Store secrets securely** (not in `.env` file)
5. **Implement proper error handling**
6. **Add rate limiting**

## Support

If you're still having issues:

1. Check backend logs for detailed error messages
2. Check browser console (F12) for frontend errors
3. Verify all redirect URIs match exactly (no trailing slashes)
4. Make sure you're using the correct Google account
5. Try clearing browser cookies and cache

## Quick Test Command

Run this to verify your OAuth setup:

```bash
cd backend
python -c "
import os
from dotenv import load_dotenv
load_dotenv()
print('GOOGLE_CLIENT_ID:', os.getenv('GOOGLE_CLIENT_ID')[:20] + '...')
print('GOOGLE_CLIENT_SECRET:', os.getenv('GOOGLE_CLIENT_SECRET')[:10] + '...')
print('GOOGLE_REDIRECT_URI:', os.getenv('GOOGLE_REDIRECT_URI'))
"
```

Should output your credentials (partially masked).
