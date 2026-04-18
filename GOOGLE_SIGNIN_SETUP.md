# Google Sign-In Setup - Quick Guide

Your Google OAuth credentials are already configured! Follow these steps to enable real Google sign-in:

## Step 1: Configure Google Cloud Console (5 minutes)

1. **Open Google Cloud Console:**
   - Go to: https://console.cloud.google.com/apis/credentials
   - Sign in with your Google account

2. **Find Your OAuth Client:**
   - Look for client ID starting with: `788308609912-2hj05ni90da7ttrkav1lo25m8t5t7ub5`
   - Click the pencil icon (Edit) next to it

3. **Add Redirect URIs:**
   In the "Authorized redirect URIs" section, add these 4 URIs:
   ```
   http://localhost:8000/auth/google/callback
   http://localhost:8000/api/integrations/callback/gmail
   http://localhost:8000/api/integrations/callback/drive
   http://localhost:8000/api/integrations/callback/calendar
   ```

4. **Add JavaScript Origins:**
   In the "Authorized JavaScript origins" section, add:
   ```
   http://localhost:5173
   http://localhost:8000
   ```

5. **Save Changes**

## Step 2: Enable Required APIs

1. Go to: https://console.cloud.google.com/apis/library
2. Search and enable each of these:
   - **Gmail API**
   - **Google Drive API**
   - **Google Calendar API**
   - **Google People API** (for profile info)

## Step 3: Configure OAuth Consent Screen

1. Go to: https://console.cloud.google.com/apis/credentials/consent
2. If not already configured:
   - Choose "External" user type
   - Fill in app name: "Omni Copilot"
   - Add your email as support and developer contact
3. **Add Test Users:**
   - Click "Add Users"
   - Add your Google email address
   - This allows you to test while the app is in development

## Step 4: Test the Sign-In

1. **Start Backend:**
   ```bash
   cd backend
   python -m uvicorn app.main:app --reload
   ```

2. **Start Frontend:**
   ```bash
   cd frontend
   npm run dev
   ```

3. **Test Login:**
   - Open: http://localhost:5173
   - Click "Sign in with Google"
   - You should see Google's login page
   - Sign in with your Google account
   - Grant permissions
   - You should be redirected back to the app

## Troubleshooting

### Error: "redirect_uri_mismatch"
- Double-check all 4 redirect URIs are added exactly as shown above
- No trailing slashes
- Make sure you saved changes in Google Cloud Console

### Error: "access_denied" or "This app isn't verified"
- Add yourself as a test user in OAuth consent screen
- Click "Advanced" → "Go to Omni Copilot (unsafe)" during testing

### Error: "invalid_client"
- Verify your credentials in backend/.env match Google Cloud Console
- Restart the backend after any .env changes

### Still not working?
Run this diagnostic:
```bash
cd backend
python test_google_oauth.py
```

## What Happens After Sign-In?

1. You'll be redirected to the onboarding page
2. You can connect Gmail, Drive, and Calendar integrations
3. Each integration will ask for specific permissions
4. Once connected, you can chat and search across all your data

## Security Note

These credentials are for development only. For production:
- Use environment variables (not .env files)
- Verify your app with Google
- Use HTTPS for all redirect URIs
- Update redirect URIs to your production domain
