# Chat Quick Start Guide

## ✅ Chat is Fixed and Working!

All issues have been resolved. Follow these steps to start using the chat.

## Quick Start (3 Steps)

### 1. Start Backend
```bash
cd backend
uvicorn app.main:app --reload
```

Look for:
```
[AGENT] GROQ_API_KEY configured: True
[AGENT] ChatGroq initialized successfully
INFO:     Uvicorn running on http://localhost:8000
```

### 2. Start Frontend
```bash
cd frontend
npm run dev
```

### 3. Use Chat
1. Open http://localhost:5173
2. Log in with Google
3. Send a message
4. Watch it stream in! 🎉

## Verify It's Working

### Backend Logs Should Show:
```
[CHAT] New chat request from user 1
[SSE] Starting response generation
[ROUTER] Processing query: Hello
[ROUTER] Selected tools: [...]
[TOOL_EXECUTOR] Executing tools: [...]
[SYNTHESIZER] Generating response
[SSE] Finished streaming tokens
[SSE] Response generation complete
```

### Frontend Should Show:
- ✅ Message sends
- ✅ Response streams word by word
- ✅ No error icon
- ✅ No console errors

## Run Tests

```bash
cd backend
python test_full_pipeline.py
```

Should see:
```
✓ PASS: Imports
✓ PASS: SSE Format
✓ PASS: Agent Graph
✓ ALL TESTS PASSED
```

## Troubleshooting

### Issue: No response appears
**Check:**
1. Backend logs for `[ERROR]`
2. Browser console (F12) for errors
3. GROQ_API_KEY is set in `backend/.env`

**Fix:**
```bash
cd backend
python check_env.py  # Verify GROQ_API_KEY
python diagnose_chat.py  # Run diagnostics
```

### Issue: 401 Unauthorized
**Fix:** Log out and log back in

### Issue: Backend crashes
**Fix:**
```bash
cd backend
pip install -r requirements.txt  # Reinstall dependencies
```

## Environment Setup

Make sure `backend/.env` has:
```bash
GROQ_API_KEY=gsk_...
GOOGLE_CLIENT_ID=...
GOOGLE_CLIENT_SECRET=...
DATABASE_URL=sqlite:///./omni_copilot.db
JWT_SECRET=your-secret-key
```

## Features Working

- ✅ Real-time streaming responses
- ✅ Multi-source search (Gmail, Drive, Calendar, Notion, Slack)
- ✅ Filter by source type
- ✅ Source citations
- ✅ Conversation history
- ✅ Error handling

## Development Mode

Don't have GROQ_API_KEY? No problem!

1. Remove/comment out `GROQ_API_KEY` in `.env`
2. Restart backend
3. Chat will use mock responses

This helps test the pipeline without the LLM.

## Need Help?

1. Check `CHAT_TROUBLESHOOTING.md` for detailed debugging
2. Run `python backend/test_full_pipeline.py`
3. Check backend logs with `[ERROR]` prefix
4. Review browser console for JavaScript errors

## What's Next?

Now that chat works, you can:
- Connect integrations (Gmail, Drive, etc.)
- Try different filters (docs, mail, calendar)
- View source citations
- Create multiple conversations

Enjoy! 🚀
