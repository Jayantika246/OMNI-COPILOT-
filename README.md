# Omni Copilot

A unified AI-powered workspace that searches across all your tools - Gmail, Google Drive, Calendar, Notion, and Slack.

## Features

- 🔍 **Unified Search**: Search across all your connected tools in one place
- 💬 **AI Chat Interface**: Natural language queries powered by Groq LLM
- 🔗 **Multiple Integrations**: Gmail, Google Drive, Calendar, Notion, Slack
- 🎯 **Smart Filtering**: Filter results by source type
- 📊 **Source Citations**: See where information comes from
- 🔄 **Real-time Streaming**: Get responses as they're generated

## Quick Start

### Prerequisites

- Python 3.9+
- Node.js 18+
- Google Cloud account (for OAuth)
- Groq API key (for LLM)

### 1. Clone and Install

```bash
# Clone the repository
git clone <your-repo-url>
cd omni-copilot

# Install backend dependencies
cd backend
pip install -r requirements.txt

# Install frontend dependencies
cd ../frontend
npm install
```

### 2. Set Up Google OAuth ⚠️ REQUIRED

**You MUST configure Google OAuth to use real Google login.**

📖 **See `GOOGLE_OAUTH_COMPLETE_SETUP.md` for complete step-by-step instructions**

Quick summary:
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Enable Gmail, Drive, and Calendar APIs
3. Configure OAuth consent screen
4. Create OAuth 2.0 credentials
5. Add these redirect URIs:
   ```
   http://localhost:8000/auth/google/callback
   http://localhost:8000/api/integrations/callback/gmail
   http://localhost:8000/api/integrations/callback/drive
   http://localhost:8000/api/integrations/callback/calendar
   ```
6. Copy Client ID and Client Secret to `.env`

### 3. Configure Environment

Create `backend/.env`:

```bash
# Google OAuth (REQUIRED)
GOOGLE_CLIENT_ID=your-client-id-from-google-cloud
GOOGLE_CLIENT_SECRET=your-client-secret-from-google-cloud
GOOGLE_REDIRECT_URI=http://localhost:8000/auth/google/callback

# Groq API (REQUIRED)
GROQ_API_KEY=your-groq-api-key

# Database
DATABASE_URL=sqlite:///./omni_copilot.db

# JWT
JWT_SECRET=your-secret-key-here
JWT_ALGORITHM=HS256
JWT_EXPIRATION_MINUTES=43200

# Frontend
FRONTEND_URL=http://localhost:5173
```

### 4. Start the Servers

**Terminal 1 - Backend:**
```bash
cd backend
python -m uvicorn app.main:app --reload
```

**Terminal 2 - Frontend:**
```bash
cd frontend
npm run dev
```

### 5. Test the Complete Flow

1. **Login**: http://localhost:5173 → Click "Sign in with Google"
2. **Onboarding**: Connect Gmail integration
3. **Workspace**: Send message "Find emails from last week"
4. **Results**: See real Gmail results streaming in

## Current Credentials Status

Your `.env` file currently has:
- `GOOGLE_CLIENT_ID`: `788308609912-2hj05ni90da7ttrkav1lo25m8t5t7ub5...`
- `GOOGLE_CLIENT_SECRET`: `GOCSPX-njcyTU1_yzLoVMccpfexsZq8Bi2`

⚠️ **These appear to be real credentials, but you need to verify:**
1. They're configured in Google Cloud Console
2. All 4 redirect URIs are added
3. Required APIs are enabled
4. You're added as a test user

## Troubleshooting

### "redirect_uri_mismatch"
- Go to Google Cloud Console → Credentials
- Edit OAuth client
- Add all 4 redirect URIs exactly as shown above

### "access_denied"
- Go to OAuth consent screen
- Add your email to "Test users"

### Chat not working
- Check `GROQ_API_KEY` in `.env`
- See `CHAT_TROUBLESHOOTING.md`

### No Gmail results
- Verify Gmail integration is connected
- Check Gmail API is enabled
- Check backend logs for errors

## Documentation

- `GOOGLE_OAUTH_COMPLETE_SETUP.md` - Complete OAuth setup guide
- `CHAT_TROUBLESHOOTING.md` - Chat debugging
- `CHAT_FIX_COMPLETE.md` - Recent fixes
- `IMPLEMENTATION_STATUS.md` - Feature status

## Architecture

- **Frontend**: React + TypeScript + Vite
- **Backend**: FastAPI + Python
- **LLM**: Groq (Llama 3.3 70B)
- **Agent**: LangGraph
- **Auth**: Google OAuth 2.0 + JWT

## Development

```bash
# Run backend tests
cd backend
python test_full_pipeline.py

# Run frontend tests
cd frontend
npm test

# Dev login (skip OAuth)
# Click "Dev Login" button on login page
```

## Status

✅ Chat working  
✅ OAuth configured  
✅ Gmail integration ready  
✅ Real-time streaming  
✅ Multi-source search  

---

**Need help?** Check the troubleshooting guides or open an issue.
