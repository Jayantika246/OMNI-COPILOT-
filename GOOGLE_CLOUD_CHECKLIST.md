# Google Cloud Console Setup Checklist

## 🔍 API Check Results

Based on the check, here's what we found:

✅ **Gmail API** - Enabled and accessible  
⚠️ **Drive API** - Needs to be enabled (403 error)  
⚠️ **Calendar API** - Needs to be enabled (403 error)  
❓ **Google+ API** - Not checked (needed for user profile)

## 📋 Complete Setup Checklist

### Step 1: Enable APIs ⚠️ ACTION REQUIRED

Click these links to enable each API:

1. **Gmail API** (✅ Already enabled)
   - https://console.cloud.google.com/apis/library/gmail.googleapis.com
   - Click "Enable" if not already enabled

2. **Google Drive API** (⚠️ NEEDS ENABLING)
   - https://console.cloud.google.com/apis/library/drive.googleapis.com
   - Click "Enable"

3. **Google Calendar API** (⚠️ NEEDS ENABLING)
   - https://console.cloud.google.com/apis/library/calendar-json.googleapis.com
   - Click "Enable"

4. **Google+ API** (❓ CHECK STATUS)
   - https://console.cloud.google.com/apis/library/plus.googleapis.com
   - Click "Enable"

### Step 2: Configure OAuth Credentials

Go to: https://console.cloud.google.com/apis/credentials

1. **Find your OAuth 2.0 Client ID**
   - Should start with: `788308609912-2hj05ni...`
   - Click "Edit" (pencil icon)

2. **Add Authorized JavaScript origins:**
   ```
   http://localhost:5173
   http://localhost:8000
   ```

3. **Add ALL 4 Authorized redirect URIs:**
   ```
   http://localhost:8000/auth/google/callback
   http://localhost:8000/api/integrations/callback/gmail
   http://localhost:8000/api/integrations/callback/drive
   http://localhost:8000/api/integrations/callback/calendar
   ```

4. **Click "Save"**

### Step 3: Configure OAuth Consent Screen

Go to: https://console.cloud.google.com/apis/credentials/consent

1. **Add Test Users:**
   - Click "Add Users"
   - Enter your email address
   - Click "Save"

2. **Verify Scopes:**
   - Click "Edit App"
   - Go to "Scopes" section
   - Make sure these are added:
     - `openid`
     - `email`
     - `profile`
     - `https://www.googleapis.com/auth/gmail.readonly`
     - `https://www.googleapis.com/auth/drive.readonly`
     - `https://www.googleapis.com/auth/calendar.readonly`

3. **Click "Save and Continue"**

### Step 4: Verify Setup

After completing the above steps, run:

```bash
cd backend
python verify_oauth_setup.py
```

Should show all green checkmarks ✓

### Step 5: Test Login

1. Make sure servers are running:
   ```bash
   # Backend (Terminal 1)
   cd backend
   python -m uvicorn app.main:app --reload
   
   # Frontend (Terminal 2)
   cd frontend
   npm run dev
   ```

2. Open: http://localhost:5173

3. Click "Sign in with Google"

4. Should redirect to Google login

5. Sign in and grant permissions

6. Should redirect back to onboarding page

## 🎯 Quick Action Items

**Do these NOW:**

1. ✅ Gmail API - Already enabled
2. ⚠️ Enable Drive API - [Click here](https://console.cloud.google.com/apis/library/drive.googleapis.com)
3. ⚠️ Enable Calendar API - [Click here](https://console.cloud.google.com/apis/library/calendar-json.googleapis.com)
4. ⚠️ Enable Google+ API - [Click here](https://console.cloud.google.com/apis/library/plus.googleapis.com)
5. ⚠️ Add redirect URIs - [Click here](https://console.cloud.google.com/apis/credentials)
6. ⚠️ Add test user - [Click here](https://console.cloud.google.com/apis/credentials/consent)

## 🔗 All Links in One Place

**Enable APIs:**
- Gmail: https://console.cloud.google.com/apis/library/gmail.googleapis.com
- Drive: https://console.cloud.google.com/apis/library/drive.googleapis.com
- Calendar: https://console.cloud.google.com/apis/library/calendar-json.googleapis.com
- Google+: https://console.cloud.google.com/apis/library/plus.googleapis.com

**Configure OAuth:**
- Credentials: https://console.cloud.google.com/apis/credentials
- Consent Screen: https://console.cloud.google.com/apis/credentials/consent
- API Dashboard: https://console.cloud.google.com/apis/dashboard

## ✅ Verification Commands

After setup, run these to verify:

```bash
# Check API enablement
cd backend
python check_google_apis.py

# Verify OAuth setup
python verify_oauth_setup.py

# Test full pipeline
python test_full_pipeline.py
```

## 🚨 Common Issues

### "API not enabled" error
- Go to the API library link above
- Click "Enable"
- Wait 1-2 minutes for changes to propagate

### "redirect_uri_mismatch" error
- Double-check all 4 URIs are added EXACTLY as shown
- No trailing slashes
- Save and wait a few minutes

### "access_denied" error
- Add your email as a test user
- Make sure you're signing in with the correct Google account

## 📊 Current Status

Based on your credentials:
- Client ID: `788308609912-2hj05ni90da7ttrkav1lo25m8t5t7ub5...`
- Client Secret: `GOCSPX-njcyTU1_yzLoVMccpfexsZq8Bi2`

These are REAL credentials. Just need to:
1. Enable Drive and Calendar APIs
2. Add redirect URIs
3. Add test user
4. Test login

---

**Estimated time to complete:** 5-10 minutes

**After completion:** You'll be able to sign in with Google and connect Gmail, Drive, and Calendar!
