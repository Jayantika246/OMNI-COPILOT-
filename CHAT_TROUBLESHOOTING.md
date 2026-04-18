# Chat Troubleshooting Guide

This guide helps you debug and fix chat issues in Omni Copilot.

## Quick Diagnosis

### Step 1: Run the diagnostic script

```bash
cd backend
python diagnose_chat.py
```

This will check:
- Environment variables
- Database connection
- Agent graph functionality

### Step 2: Check backend logs

Start the backend with verbose logging:

```bash
cd backend
uvicorn app.main:app --reload --log-level debug
```

Look for these log messages when you send a chat message:
- `[CHAT] New chat request from user X`
- `[SSE] Starting response generation`
- `[ROUTER] Processing query`
- `[TOOL_EXECUTOR] Executing tools`
- `[SYNTHESIZER] Generating response`

### Step 3: Check browser console

Open browser DevTools (F12) and check the Console tab for errors.

Common frontend errors:
- `Failed to parse SSE message` - SSE format issue
- `Response body is null` - Backend not returning stream
- `HTTP error! status: 401` - Authentication issue
- `HTTP error! status: 500` - Backend error

## Common Issues and Fixes

### Issue 1: Empty response with error icon

**Symptoms:**
- Message sends successfully
- Error icon appears in response area
- No text displays

**Causes:**
1. SSE stream format mismatch
2. Backend error during processing
3. Missing GROQ_API_KEY

**Fix:**
1. Check backend logs for errors
2. Verify GROQ_API_KEY is set in `.env`
3. Check that SSE messages use correct format:
   ```json
   {"type": "token", "data": "word"}
   {"type": "sources", "sources": [...]}
   {"type": "done"}
   {"type": "error", "error": "message"}
   ```

### Issue 2: Backend crashes on message send

**Symptoms:**
- Backend terminal shows error
- 500 Internal Server Error

**Causes:**
1. Missing dependencies
2. Database connection issue
3. Tool initialization error

**Fix:**
1. Install all dependencies:
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

2. Check database exists:
   ```bash
   ls omni_copilot.db
   ```

3. Run migrations if needed:
   ```bash
   python -c "from app.database import engine; from app.models.base import Base; Base.metadata.create_all(bind=engine)"
   ```

### Issue 3: Authentication errors

**Symptoms:**
- 401 Unauthorized error
- "Not authenticated" message

**Fix:**
1. Clear browser localStorage
2. Log out and log back in
3. Check JWT_SECRET is set in backend `.env`

### Issue 4: GROQ API errors

**Symptoms:**
- Backend logs show GROQ API errors
- Response says "Error processing request"

**Fix:**
1. Verify GROQ_API_KEY is valid:
   ```bash
   curl https://api.groq.com/openai/v1/models \
     -H "Authorization: Bearer YOUR_KEY"
   ```

2. Check API quota/limits
3. Try a different model in `backend/app/agent/nodes.py`

### Issue 5: Tools not executing

**Symptoms:**
- Response says "no results found"
- Backend logs show tool errors

**Fix:**
1. Check Google OAuth tokens are valid
2. Verify integrations are connected in UI
3. Check tool implementations for errors

## Manual Testing

### Test SSE endpoint directly

```bash
# Get your auth token from browser localStorage
TOKEN="your_token_here"

# Send a test message
curl -N -H "Authorization: Bearer $TOKEN" \
     -H "Content-Type: application/json" \
     -d '{"message":"Hello","conversation_id":null,"filter":"all"}' \
     http://localhost:8000/api/chat
```

Expected output:
```
data: {"type":"token","data":"Hello"}
data: {"type":"token","data":"there!"}
data: {"type":"sources","sources":[...]}
data: {"type":"done"}
```

### Test agent graph directly

```python
from app.agent.graph import agent_graph

state = {
    "query": "test query",
    "user_id": 1,
    "filter": "all",
    "selected_tools": [],
    "tool_results": {},
    "final_response": "",
    "sources": []
}

result = agent_graph.invoke(state)
print(result["final_response"])
```

## Debug Mode

To run in development mode without GROQ_API_KEY:

1. Comment out or remove GROQ_API_KEY from `.env`
2. Restart backend
3. Agent will use mock responses

This helps isolate whether the issue is with:
- The agent graph itself
- The GROQ API integration
- The SSE streaming

## Logging

Add more detailed logging:

```python
# In backend/app/api/chat.py
import logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

# Add logger.debug() statements throughout
logger.debug(f"Processing message: {message}")
```

## Still Having Issues?

1. Check all environment variables are set correctly
2. Verify all dependencies are installed
3. Make sure database is initialized
4. Check network tab in browser DevTools
5. Look for CORS errors
6. Verify backend and frontend URLs match

## Recent Fixes Applied

The following issues have been fixed:

1. ✅ SSE message format - now uses `data` key for tokens
2. ✅ Error message format - now uses `error` key
3. ✅ Import conflicts - Message model renamed to MessageModel
4. ✅ Async/sync issues - tool_executor_node now synchronous
5. ✅ Added comprehensive logging throughout
6. ✅ Better error handling in all nodes

## Next Steps

If chat is still not working after trying these fixes:

1. Run `python backend/diagnose_chat.py`
2. Check backend terminal for `[CHAT]`, `[SSE]`, `[ROUTER]`, `[TOOL_EXECUTOR]`, `[SYNTHESIZER]` logs
3. Check browser console for errors
4. Verify the SSE stream is being received (Network tab → chat request → Response)
