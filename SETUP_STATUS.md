# Setup Status - What You Need to Do

## 🎯 Current Status

### ✅ What's Already Done

1. **Backend Code** - OAuth flow fully implemented
2. **Frontend Code** - Token handling and redirects working
3. **Environment Variables** - Real credentials configured in `.env`
4. **Servers Running** - Backend (port 8000) and Frontend (port 5173)
5. **Documentation** - Complete setup guides created

### ⚠️ What YOU Need to Do (5-10 minutes)

Based on the API check, you need to:

1. **Enable Google Drive API** ⚠️ REQUIRED
2. **Enable Google Calendar API** ⚠️ REQUIRED  
3. **Enable Google+ API** ⚠️ REQUIRED
4. **Add 4 Redirect URIs** ⚠️ REQUIRED
5. **Add yourself as test user** ⚠️ REQUIRED

## 📋 Quick Action Plan

### Action 1: Enable APIs (2 minutes)

Click each link and click "Enable":

1. Drive API: https://console.cloud.google.com/apis/library/drive.googleapis.com
2. Calendar API: https://console.cloud.google.com/apis/library/calendar-json.googleapis.com
3. Google+ API: https://console.cloud.google.com/apis/library/plus.googleapis.com

### Action 2: Add Redirect URIs (3 minutes)

1. Go to: https://console.cloud.google.com/apis/credentials
2. Click on your OAuth client (starts with `788308609912...`)
3. Add these 4 URIs under "Authorized redirect URIs":
   ```
   http://localhost:8000/auth/google/callback
   http://localhost:8000/api/integrations/callback/gmail
   http://localhost:8000/api/integrations/callback/drive
   http://localhost:8000/api/integrations/callback/calendar
   ```
4. Click "Save"

### Action 3: Add Test User (1 minute)

1. Go to: https://console.cloud.google.com/apis/credentials/consent
2. Scroll to "Test users"
3. Click "Add Users"
4. Enter your email address
5. Click "Save"

### Action 4: Verify Setup (1 minute)

```bash
cd backend
python verify_oauth_setup.py
```

Should show all ✓ checkmarks.

### Action 5: Test Login (2 minutes)

1. Open: http://localhost:5173
2. Click "Sign in with Google"
3. Sign in with your Google account
4. Grant permissions
5. Should redirect to onboarding page ✅

## 📊 API Check Results

```
✅ Gmail API      - Enabled
⚠️  Drive API     - NEEDS ENABLING
⚠️  Calendar API  - NEEDS ENABLING
❓ Google+ API   - CHECK STATUS
```

## 🔗 All Links You Need

**Enable APIs:**
- https://console.cloud.google.com/apis/library/drive.googleapis.com
- https://console.cloud.google.com/apis/library/calendar-json.googleapis.com
- https://console.cloud.google.com/apis/library/plus.googleapis.com

**Configure OAuth:**
- https://console.cloud.google.com/apis/credentials
- https://console.cloud.google.com/apis/credentials/consent

## 📚 Documentation

- `GOOGLE_CLOUD_CHECKLIST.md` - Detailed checklist with all steps
- `GOOGLE_OAUTH_COMPLETE_SETUP.md` - Complete setup guide
- `OAUTH_QUICK_REFERENCE.md` - Quick reference card
- `README.md` - Project overview and quick start

## 🧪 Testing Commands

After completing the setup:

```bash
# 1. Check APIs
python backend/check_google_apis.py

# 2. Verify OAuth
python backend/verify_oauth_setup.py

# 3. Test pipeline
python backend/test_full_pipeline.py

# 4. Test login
# Open http://localhost:5173
```

## ✅ Success Criteria

You'll know it's working when:

1. ✅ All APIs show as enabled in Google Cloud Console
2. ✅ `verify_oauth_setup.py` shows all green checkmarks
3. ✅ Login redirects to Google successfully
4. ✅ After login, redirects back to onboarding page
5. ✅ Can connect Gmail integration
6. ✅ Chat returns Gmail results

## 🚀 Next Steps After Setup

Once OAuth is working:

1. **Test Gmail Integration:**
   - Go to onboarding
   - Click "Connect" on Gmail
   - Grant permissions
   - Should show "Connected"

2. **Test Chat:**
   - Go to workspace
   - Type: "Find emails from last week"
   - Should see Gmail results

3. **Connect More Integrations:**
   - Drive, Calendar, Notion, Slack
   - Each follows the same OAuth flow

## 🆘 Need Help?

If you get stuck:

1. Check `GOOGLE_CLOUD_CHECKLIST.md` for detailed steps
2. Run `python backend/check_google_apis.py` to see status
3. Check backend logs for `[AUTH]` messages
4. Check browser console (F12) for errors

---

**Current Time Estimate:** 5-10 minutes to complete all actions

**Servers Status:** ✅ Running (Backend: 8000, Frontend: 5173)

**Ready to start?** Begin with Action 1 above! 🚀
