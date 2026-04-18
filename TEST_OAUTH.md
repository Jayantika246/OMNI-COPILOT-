# Test OAuth Flow - Step by Step

## Current Situation

You clicked "Dev Login" which created a test user. This bypasses Google OAuth, so you can't connect real integrations.

## Fix: Use Real Google Login

### Step 1: Clear Browser Data

1. Open DevTools (F12)
2. Application tab → Storage → "Clear site data"
3. Refresh page

### Step 2: Click "Sign in with Google"

**DO NOT click "Dev Login"!**

1. Go to http://localhost:5173
2. Click the BLUE "Sign in with Google" button
3. You'll be redirected to Google
4. Sign in with your Google account
5. Grant permissions
6. You'll be redirected back to /onboarding

### Step 3: Connect Gmail

1. You should now be on the onboarding page
2. Click "Connect" on the Gmail card
3. You'll be redirected to Google again
4. Grant Gmail read permissions
5. You'll be redirected back
6. Gmail card should show "✓ Connected"

### Step 4: Go to Workspace

1. Click "Continue to Workspace"
2. Send a message like "Find emails from last week"
3. You should get real Gmail results!

## Why This Matters

| Dev Login | Real Google Login |
|-----------|-------------------|
| ❌ No OAuth tokens | ✅ Has OAuth tokens |
| ❌ Can't connect Gmail | ✅ Can connect Gmail |
| ❌ No real email data | ✅ Real email data |
| ✅ Quick testing | ✅ Full functionality |

## Debugging

If buttons still don't work after using real Google login:

1. **Check Console** (F12 → Console)
   - Look for errors when clicking "Connect"
   
2. **Check Network** (F12 → Network)
   - Click "Connect" on Gmail
   - Look for `/api/integrations/connect/gmail` request
   - Check if it returns a URL

3. **Check Token** (F12 → Console)
   ```javascript
   localStorage.getItem('token')
   ```
   Should show a JWT token

## Manual OAuth Test

If automatic redirect doesn't work, try manual:

1. Get OAuth URL:
   ```javascript
   fetch('http://localhost:8000/api/integrations/connect/gmail', {
     method: 'POST',
     headers: {
       'Authorization': 'Bearer ' + localStorage.getItem('token')
     }
   })
   .then(r => r.json())
   .then(d => console.log(d.url))
   ```

2. Copy the URL from console
3. Paste in browser
4. Complete OAuth flow

## Expected Backend Logs

When you click "Connect", backend should show:
```
POST /api/integrations/connect/gmail
Generating OAuth URL...
```

When you return from Google:
```
GET /api/integrations/callback/gmail?code=...
Storing OAuth tokens...
```

## Still Not Working?

Share:
1. Browser console errors (F12 → Console)
2. Network requests (F12 → Network → filter by "integrations")
3. Backend logs (from terminal)

---

**Remember**: Use "Sign in with Google", NOT "Dev Login"!
