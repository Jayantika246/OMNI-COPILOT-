# 🚀 Omni Copilot - Quick Start Guide

## ✅ Application is Running!

Your Omni Copilot application is now live and accessible:

- **Frontend**: http://localhost:5173
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

## 🎯 How to Access the App

### Option 1: Dev Login (Recommended for Testing)

1. Open http://localhost:5173 in your browser
2. Click **"🚀 Dev Login (Skip OAuth)"** button
3. You'll be automatically logged in as a test user
4. You'll be redirected to the workspace

**This is the easiest way to explore the app without setting up OAuth!**

### Option 2: Google OAuth (Requires Setup)

If you see "invalid_client" error with Google login, you need to:

1. Go to https://console.cloud.google.com/apis/credentials
2. Get your OAuth 2.0 credentials
3. Update `backend/.env` with:
   ```bash
   GOOGLE_CLIENT_ID=your-actual-client-id.apps.googleusercontent.com
   GOOGLE_CLIENT_SECRET=GOCSPX-your-actual-secret
   ```
4. Restart the backend server

See `GOOGLE_OAUTH_SETUP.md` for detailed instructions.

## 🎨 What You Can Do

### With Dev Login:
- ✅ Explore the full UI
- ✅ Test the chat interface
- ✅ See suggestion chips
- ✅ View the integrations panel
- ✅ Test conversation history
- ✅ Experience the complete user flow

### With Real OAuth:
- ✅ Everything above, PLUS:
- ✅ Search your Gmail
- ✅ Search Google Drive files
- ✅ View Calendar events
- ✅ Search Notion pages
- ✅ Search Slack messages

## 📱 Application Features

### 1. Landing Page
- Modern hero section
- Feature highlights
- Call-to-action buttons

### 2. Login Page
- Google OAuth login
- **Dev Login bypass** (no setup needed!)

### 3. Onboarding
- Connect integrations (Gmail, Drive, Calendar, Notion, Slack)
- Skip and connect later option

### 4. Main Workspace
- **Chat Interface**: Ask questions across all your tools
- **Filter Pills**: Filter by docs, mail, calendar, or all
- **Suggestion Chips**: Smart suggestions based on connected integrations
- **Source Cards**: See where information came from
- **Integrations Panel**: Manage your connected services
- **Real-time Streaming**: Watch responses appear in real-time

## 🔧 Environment Variables

Your `backend/.env` file should have:

```bash
# Database
DATABASE_URL=sqlite:///./omni_copilot.db

# JWT (for authentication)
JWT_SECRET=your-secret-key-here-change-in-production

# Google OAuth (optional - use Dev Login to skip)
GOOGLE_CLIENT_ID=your-client-id.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=GOCSPX-your-secret

# Groq API (for LLM responses)
GROQ_API_KEY=your-groq-api-key

# Pinecone (for semantic search - optional)
PINECONE_API_KEY=your-pinecone-key
PINECONE_INDEX_NAME=omni-copilot

# OpenAI (for embeddings - optional)
OPENAI_API_KEY=your-openai-key
```

## 🧪 Testing the App

### 1. Test Dev Login
```bash
# Should return a JWT token and user info
curl -X POST http://localhost:8000/auth/dev-login
```

### 2. Test Chat Endpoint
```bash
# Replace YOUR_TOKEN with the token from dev-login
curl -X POST http://localhost:8000/api/chat \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello!", "filter": "all"}'
```

### 3. Test Health Check
```bash
curl http://localhost:8000/health
```

## 🐛 Troubleshooting

### "Invalid Client" Error
- Use the **Dev Login** button instead
- Or update your Google OAuth credentials (see GOOGLE_OAUTH_SETUP.md)

### Backend Not Starting
```bash
cd backend
pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

### Frontend Not Starting
```bash
cd frontend
npm install
npm run dev
```

### Database Issues
```bash
cd backend
python -c "from app.database import init_db; init_db()"
```

## 📚 Architecture

### Backend (FastAPI)
- **Auth**: JWT-based authentication with OAuth support
- **Tools**: LangChain-based tools for Gmail, Drive, Calendar, Notion, Slack
- **Agent**: LangGraph orchestration with parallel tool execution
- **Semantic Search**: Pinecone + OpenAI embeddings
- **Streaming**: Server-Sent Events for real-time responses

### Frontend (React + TypeScript)
- **State Management**: Zustand stores
- **Routing**: React Router
- **Styling**: CSS Modules with design tokens
- **API**: Fetch API with streaming support

## 🎉 Next Steps

1. **Click Dev Login** to access the app immediately
2. Explore the chat interface and try asking questions
3. Check out the integrations panel
4. (Optional) Set up real OAuth for actual tool integration

Enjoy exploring Omni Copilot! 🚀
