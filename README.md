# Omni Copilot 🤖

An AI-powered unified workspace that connects all your productivity tools in one intelligent interface. Search across Gmail, Google Drive, Calendar, Notion, Slack, Discord, and GitHub using natural language.

## ✨ Features

### 🔗 Integrations
- **Gmail** - Search emails, send messages, smart date filtering
- **Google Drive** - Search documents and files
- **Google Calendar** - Fetch and manage events
- **Google Meet** - Schedule and manage meetings
- **Notion** - Search pages and databases
- **Slack** - Search messages and channels
- **Discord** - Search servers and messages
- **GitHub** - List repos, search code, summarize projects

### 🤖 AI-Powered
- Natural language queries across all platforms
- Intelligent tool selection based on context
- Streaming responses with real-time updates
- Conversation history and context awareness
- Powered by Llama 3.3 70B via Groq

### 🎨 Modern UI
- Clean, dark-themed interface
- Real-time chat with typing indicators
- Source cards with rich metadata
- Filter by integration type (docs, mail, calendar)
- Responsive design

## 🏗️ Architecture

### Backend (Python/FastAPI)
```
backend/
├── app/
│   ├── agent/          # LangGraph AI agent
│   ├── api/            # REST API endpoints
│   ├── models/         # Database models
│   ├── services/       # Business logic
│   ├── tools/          # LangChain tools for each integration
│   └── main.py         # FastAPI app
├── requirements.txt
└── .env
```

### Frontend (React/TypeScript)
```
frontend/
├── src/
│   ├── components/     # UI components
│   ├── pages/          # Page components
│   ├── stores/         # Zustand state management
│   ├── api/            # API client
│   └── types/          # TypeScript types
├── package.json
└── vite.config.ts
```

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- Node.js 18+
- Google Cloud Project (for OAuth)
- Groq API Key
- Pinecone API Key

### 1. Clone Repository
```bash
git clone https://github.com/Jayantika246/OMNI-COPILOT.git
cd OMNI-COPILOT
```

### 2. Backend Setup
```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment template
cp .env.example .env

# Edit .env with your credentials
# Required: GROQ_API_KEY, PINECONE_API_KEY, GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET
```

### 3. Frontend Setup
```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

### 4. Run Backend
```bash
cd backend
uvicorn app.main:app --reload
```

### 5. Access Application
- Frontend: http://localhost:5173
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## 🔐 OAuth Setup

### Google Cloud Console
1. Create project at https://console.cloud.google.com
2. Enable APIs: Gmail, Drive, Calendar
3. Create OAuth 2.0 credentials
4. Add redirect URIs:
   - `http://localhost:8000/auth/google/callback`
   - `http://localhost:8000/api/integrations/callback/gmail`
   - `http://localhost:8000/api/integrations/callback/google_drive`
   - `http://localhost:8000/api/integrations/callback/calendar`
   - `http://localhost:8000/api/integrations/callback/meet`

### Other Integrations
- **Notion**: https://www.notion.so/my-integrations
- **Slack**: https://api.slack.com/apps
- **Discord**: https://discord.com/developers/applications
- **GitHub**: https://github.com/settings/developers

## 📝 Environment Variables

```env
# Database
DATABASE_URL=sqlite:///./omni_copilot.db

# JWT
JWT_SECRET=your-secret-key
JWT_ALGORITHM=HS256
JWT_EXPIRATION_MINUTES=43200

# Google OAuth
GOOGLE_CLIENT_ID=your-client-id
GOOGLE_CLIENT_SECRET=your-client-secret
GOOGLE_REDIRECT_URI=http://localhost:8000/auth/google/callback

# AI & Vector Search
GROQ_API_KEY=your-groq-api-key
PINECONE_API_KEY=your-pinecone-key
PINECONE_INDEX_NAME=omni-copilot

# Integration OAuth (optional)
NOTION_CLIENT_ID=your-notion-client-id
NOTION_CLIENT_SECRET=your-notion-secret
SLACK_CLIENT_ID=your-slack-client-id
SLACK_CLIENT_SECRET=your-slack-secret
DISCORD_CLIENT_ID=your-discord-client-id
DISCORD_CLIENT_SECRET=your-discord-secret
GITHUB_CLIENT_ID=your-github-client-id
GITHUB_CLIENT_SECRET=your-github-secret

# Frontend
FRONTEND_URL=http://localhost:5173
```

## 🛠️ Tech Stack

### Backend
- **FastAPI** - Modern Python web framework
- **LangChain** - AI agent framework
- **LangGraph** - Agent workflow orchestration
- **Groq** - LLM inference (Llama 3.3 70B)
- **SQLAlchemy** - Database ORM
- **Pinecone** - Vector database for semantic search
- **httpx** - Async HTTP client

### Frontend
- **React 18** - UI library
- **TypeScript** - Type safety
- **Vite** - Build tool
- **Zustand** - State management
- **React Router** - Navigation

## 📚 API Endpoints

### Authentication
- `POST /auth/register` - Register new user
- `POST /auth/login` - Login user
- `GET /auth/google` - Google OAuth
- `GET /auth/google/callback` - OAuth callback

### Integrations
- `GET /api/integrations` - List user integrations
- `POST /api/integrations/connect/{provider}` - Connect integration
- `GET /api/integrations/callback/{provider}` - OAuth callback
- `DELETE /api/integrations/disconnect/{provider}` - Disconnect

### Chat
- `POST /api/chat` - Send message (streaming)
- `GET /api/conversations` - List conversations
- `GET /api/conversations/{id}` - Get conversation
- `DELETE /api/conversations/{id}` - Delete conversation

### GitHub
- `GET /api/integrations/github/repos` - List repositories
- `POST /api/integrations/github/issues` - Create issue
- `POST /api/integrations/github/pulls` - Create pull request
- `GET /api/integrations/github/summarize` - Summarize repo

## 🧪 Testing

```bash
# Backend tests
cd backend
pytest

# Frontend tests
cd frontend
npm test
```

## 📦 Deployment

### Backend (Railway/Render/Fly.io)
1. Set environment variables
2. Deploy with `uvicorn app.main:app --host 0.0.0.0 --port $PORT`

### Frontend (Vercel/Netlify)
1. Build: `npm run build`
2. Deploy `dist/` folder
3. Set `VITE_API_URL` to backend URL

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## 📄 License

MIT License - see LICENSE file for details

## 👤 Author

**Jayantika Bhardwaj**
- GitHub: [@Jayantika246](https://github.com/Jayantika246)
- Project: [OMNI-COPILOT](https://github.com/Jayantika246/OMNI-COPILOT)

## 🙏 Acknowledgments

- LangChain for AI agent framework
- Groq for fast LLM inference
- All the amazing open-source libraries used in this project

---

Made with ❤️ by Jayantika Bhardwaj
