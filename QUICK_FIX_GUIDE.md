# Quick Fix Guide - Get OAuth Working

## The Problem

You're seeing:
- ❌ Buttons not working
- ❌ Can't connect integrations
- ❌ Using dev login (test user) instead of real Google OAuth

## The Solution

You need to use REAL Google OAuth, not the dev login button.

## Step-by-Step Fix

### 1. Clear Everything
```
1. Open browser DevTools (F12)
2. Go to Application tab → Storage → Clear site data
3. Close and reopen the browser tab
```

### 2. Use Real Google Login

```
1. Go to: http://localhost:5173
2. Click "Sign in with Google" (NOT "Dev Login")
3. Sign in with your real Google account
4. Grant permissions
5. You'll be redirected to onboarding
```

### 3. Connect Gmail

```
1. On onboarding page, click "Connect" on Gmail card
2. This will redirect to Google OAuth
3. Grant Gmail permissions
4. You'll be redirected back
5. Gmail should show "Connected"
```

### 4. Go to Workspace

```
1. Click "Continue to Workspace"
2. Now you can chat and get real Gmail results
```

## Why Dev Login Doesn't Work for Integrations

The "Dev Login" button creates a test user WITHOUT any OAuth tokens. This means:
- ❌ No Gmail access token
- ❌ No Drive access token  
- ❌ Can't connect integrations
- ❌ Can't search emails

You MUST use real Google OAuth to get access tokens!

## Quick Test

Open browser console (F12) and run:
```javascript
localStorage.getItem('token')
```

If you see a token, you're logged in. But you still need to connect integrations via Google OAuth.

## The Correct Flow

```
1. Login Page
   ↓ Click "Sign in with Google"
2. Google Login
   ↓ Grant permissions
3. Onboarding Page
   ↓ Click "Connect" on Gmail
4. Google Permissions
   ↓ Grant Gmail access
5. Onboarding Page (Gmail connected)
   ↓ Click "Continue to Workspace"
6. Workspace
   ↓ Send message
7. Get real Gmail results! ✅
```

## If Buttons Still Don't Work

Check browser console for errors:
```
1. Press F12
2. Go to Console tab
3. Look for red errors
4. Share them with me
```

## Alternative: Use Dev Login for Testing Chat Only

If you just want to test the chat (without real Gmail):
```
1. Click "Dev Login"
2. Go to workspace
3. Send a message
4. You'll get a response (but no real Gmail data)
```

This is useful for testing the chat interface, but won't give you real integration results.

## Need Real Gmail Results?

You MUST:
1. Use "Sign in with Google" (not Dev Login)
2. Connect Gmail integration via OAuth
3. Then chat will return real Gmail results

---

**TL;DR**: Use "Sign in with Google" button, not "Dev Login"!
