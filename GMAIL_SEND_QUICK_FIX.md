# Gmail Send - Quick Fix Guide

## The Problem
❌ `ACCESS_TOKEN_SCOPE_INSUFFICIENT` error when sending emails

## The Solution
✅ Old tokens deleted - users must reconnect Gmail

## What You Need to Do

### Step 1: Reconnect Gmail
1. Open your app
2. Go to **Integrations** panel
3. Find **Gmail** 
4. Click **Connect** (or Disconnect then Connect if already connected)

### Step 2: Approve New Permissions
When Google asks for permissions, you'll see:
- ✅ Read your email messages (already had this)
- ✅ **Send email on your behalf** (NEW - this is what was missing!)

Click **Allow**

### Step 3: Test It
Try sending an email:
```
"send an email to test@example.com saying hello"
```

## Why This Happened
- Gmail was connected before the send feature existed
- Old tokens only had "read" permission
- Tokens don't auto-update when new features are added
- You need to reconnect to get the new "send" permission

## Verification Scripts

Check if fix is applied:
```bash
python backend/verify_gmail_send_ready.py
```

Check current tokens:
```bash
python backend/check_gmail_token.py
```

## Status: FIXED ✅

All backend changes are complete. Users just need to reconnect Gmail to get the send permission.
