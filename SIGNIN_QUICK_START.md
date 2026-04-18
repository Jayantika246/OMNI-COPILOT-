# Google Sign-In - Quick Start ⚡

Your OAuth is configured! Just follow these 3 steps:

## Step 1: Google Cloud Console (2 minutes)

Open: https://console.cloud.google.com/apis/credentials

Find your OAuth client (starts with `788308609912-`)

Click Edit → Add these 4 redirect URIs:
```
http://localhost:8000/auth/google/callback
http://localhost:8000/api/integrations/callback/gmail
http://localhost:8000/api/integrations/callback/drive
http://localhost:8000/api/integrations/callback/calendar
```

Add these 2 JavaScript origins:
```
http://localhost:5173
http://localhost:8000
```

Click SAVE

## Step 2: Add Test User (1 minute)

Open: https://console.cloud.google.com/apis/credentials/consent

Click "Add Users" → Enter your Google email → SAVE

## Step 3: Test Sign-In (30 seconds)

Your backend is already running ✓

Start frontend:
```bash
cd frontend
npm run dev
```

Open: http://localhost:5173

Click "Sign in with Google" → Sign in → Done! 🎉

## Troubleshooting

**Error: "redirect_uri_mismatch"**
→ Double-check Step 1, make sure all 4 URIs are added exactly

**Error: "This app isn't verified"**
→ Click "Advanced" → "Go to Omni Copilot (unsafe)" (normal for testing)

**Error: "access_denied"**
→ Make sure you added yourself as test user in Step 2

## Need Help?

Run diagnostic:
```bash
cd backend
python diagnose_oauth.py
```

See detailed guide: `TEST_GOOGLE_SIGNIN.md`
