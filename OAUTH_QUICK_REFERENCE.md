# Google OAuth Quick Reference

## Your Current Setup

**Credentials in `.env`:**
- Client ID: `788308609912-2hj05ni90da7ttrkav1lo25m8t5t7ub5...`
- Client Secret: `GOCSPX-njcyTU1_yzLoVMccpfexsZq8Bi2`

⚠️ **These are REAL credentials** - verify they're configured correctly in Google Cloud Console

## Required Redirect URIs

Add ALL of these in Google Cloud Console → Credentials → OAuth client:

```
http://localhost:8000/auth/google/callback
http://localhost:8000/api/integrations/callback/gmail
http://localhost:8000/api/integrations/callback/drive
http://localhost:8000/api/integrations/callback/calendar
```

## Required APIs

Enable in Google Cloud Console → APIs & Services → Library:

- ✅ Gmail API
- ✅ Google Drive API
- ✅ Google Calendar API
- ✅ Google+ API

## OAuth Consent Screen

Add in Google Cloud Console → OAuth consent screen:

**Test Users:**
- Your email address

**Scopes:**
- `openid`
- `email`
- `profile`
- `https://www.googleapis.com/auth/gmail.readonly`
- `https://www.googleapis.com/auth/drive.readonly`
- `https://www.googleapis.com/auth/calendar.readonly`

## Quick Test

```bash
# 1. Verify setup
cd backend
python verify_oauth_setup.py

# 2. Start servers
python -m uvicorn app.main:app --reload  # Terminal 1
cd ../frontend && npm run dev             # Terminal 2

# 3. Test login
# Open http://localhost:5173
# Click "Sign in with Google"
# Should work!
```

## Common Errors

| Error | Fix |
|-------|-----|
| `redirect_uri_mismatch` | Add all 4 URIs to Google Cloud Console |
| `access_denied` | Add yourself as test user |
| `invalid_client` | Check Client ID/Secret in `.env` |
| `API not enabled` | Enable required APIs |

## Verification Checklist

Before testing, verify:

- [ ] All 4 redirect URIs added in Google Cloud Console
- [ ] All 4 APIs enabled
- [ ] Your email added as test user
- [ ] All 6 scopes added
- [ ] Client ID in `.env` matches Google Cloud Console
- [ ] Client Secret in `.env` matches Google Cloud Console
- [ ] Backend running on port 8000
- [ ] Frontend running on port 5173

## Test Flow

1. **Login**: http://localhost:5173 → "Sign in with Google"
2. **Onboarding**: Connect Gmail
3. **Workspace**: Send "Find emails from last week"
4. **Results**: See Gmail results

## Need Help?

- `GOOGLE_OAUTH_COMPLETE_SETUP.md` - Full setup guide
- `OAUTH_SETUP_COMPLETE.md` - What was fixed
- `CHAT_TROUBLESHOOTING.md` - Debugging guide

---

**Status**: ✅ Code ready | ⚠️ Verify Google Cloud Console settings
