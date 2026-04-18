# Test Google Sign-In - Step by Step

## Prerequisites Check

Run this first to verify your configuration:
```bash
cd backend
python test_google_oauth.py
```

You should see all three items marked with ✓

## Step 1: Configure Google Cloud Console

**CRITICAL:** You must add these redirect URIs in Google Cloud Console:

1. Go to: https://console.cloud.google.com/apis/credentials
2. Find your OAuth client (starts with `788308609912-`)
3. Click Edit
4. Under "Authorized redirect URIs", add:
   ```
   http://localhost:8000/auth/google/callback
   http://localhost:8000/api/integrations/callback/gmail
   http://localhost:8000/api/integrations/callback/drive
   http://localhost:8000/api/integrations/callback/calendar
   ```
5. Under "Authorized JavaScript origins", add:
   ```
   http://localhost:5173
   http://localhost:8000
   ```
6. Click SAVE

## Step 2: Add Yourself as Test User

1. Go to: https://console.cloud.google.com/apis/credentials/consent
2. Scroll to "Test users"
3. Click "Add Users"
4. Add your Google email address
5. Click SAVE

## Step 3: Enable Required APIs

1. Go to: https://console.cloud.google.com/apis/library
2. Search and enable:
   - Gmail API
   - Google Drive API
   - Google Calendar API
   - Google People API

## Step 4: Start Your Servers

**Terminal 1 - Backend:**
```bash
cd backend
python -m uvicorn app.main:app --reload
```

Wait for: `Uvicorn running on http://localhost:8000`

**Terminal 2 - Frontend:**
```bash
cd frontend
npm run dev
```

Wait for: `Local: http://localhost:5173/`

## Step 5: Test the Sign-In Flow

1. Open browser: http://localhost:5173
2. Click "Sign in with Google"
3. You should see Google's login page
4. Sign in with your Google account
5. Click "Allow" to grant permissions
6. You should be redirected back to: http://localhost:5173/onboarding

## Expected Flow

```
User clicks "Sign in with Google"
    ↓
Frontend calls: POST http://localhost:8000/auth/google
    ↓
Backend returns OAuth URL
    ↓
Browser redirects to Google login
    ↓
User signs in and grants permissions
    ↓
Google redirects to: http://localhost:8000/auth/google/callback?code=...
    ↓
Backend exchanges code for access token
    ↓
Backend gets user info from Google
    ↓
Backend creates/finds user in database
    ↓
Backend creates JWT token
    ↓
Backend redirects to: http://localhost:5173/onboarding?token=...&email=...
    ↓
Frontend saves token and user info
    ↓
User is logged in!
```

## Troubleshooting

### Error: "redirect_uri_mismatch"

**Cause:** Redirect URI not configured in Google Cloud Console

**Fix:**
1. Go to Google Cloud Console → Credentials
2. Edit your OAuth client
3. Add exact URI: `http://localhost:8000/auth/google/callback`
4. No trailing slash!
5. Save and wait 1 minute

### Error: "access_denied"

**Cause:** You're not added as a test user

**Fix:**
1. Go to OAuth consent screen
2. Add yourself as test user
3. Try again

### Error: "This app isn't verified"

**Expected during development!**

**Fix:**
1. Click "Advanced"
2. Click "Go to Omni Copilot (unsafe)"
3. This is normal for apps in testing mode

### Error: "invalid_client"

**Cause:** Wrong credentials in .env

**Fix:**
1. Check backend/.env has correct GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET
2. Restart backend server

### Backend shows error in logs

Check the backend terminal for detailed error messages. Common issues:
- Missing environment variables
- Database connection issues
- Invalid OAuth code

### Frontend shows blank page

1. Open browser console (F12)
2. Check for errors
3. Verify frontend is running on http://localhost:5173
4. Verify backend is running on http://localhost:8000

## Manual Test (Advanced)

If the automatic flow doesn't work, test manually:

```bash
cd backend
python test_oauth_flow.py
```

This will print an OAuth URL. Open it in your browser and follow the flow manually.

## Verify Everything Works

After successful sign-in:

1. You should see your email in the top-right corner
2. You should be on the onboarding page
3. You should see integration cards (Gmail, Drive, Calendar)
4. Your token should be saved (check browser localStorage)

## Next Steps

Once sign-in works:
1. Connect Gmail integration
2. Connect Drive integration
3. Connect Calendar integration
4. Test chat with real data

## Still Having Issues?

1. Check both terminal windows for errors
2. Check browser console (F12) for errors
3. Verify all redirect URIs are added in Google Cloud Console
4. Make sure you're using the correct Google account
5. Try clearing browser cookies and cache
6. Restart both servers

## Quick Checklist

- [ ] Redirect URIs added in Google Cloud Console
- [ ] JavaScript origins added in Google Cloud Console
- [ ] Test user added in OAuth consent screen
- [ ] Gmail API enabled
- [ ] Drive API enabled
- [ ] Calendar API enabled
- [ ] Backend running on port 8000
- [ ] Frontend running on port 5173
- [ ] No errors in backend logs
- [ ] No errors in frontend console
- [ ] Clicked "Sign in with Google"
- [ ] Saw Google login page
- [ ] Granted permissions
- [ ] Redirected back to app
- [ ] Logged in successfully
