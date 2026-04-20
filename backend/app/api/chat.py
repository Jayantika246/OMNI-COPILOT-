"""
Chat API endpoints with SSE streaming support.
"""
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from typing import AsyncGenerator
import json
import asyncio
import traceback

from app.database import get_db
from app.api.dependencies import get_current_user
from app.models.user import User
from app.schemas.message import MessageCreate
from app.services.chat_service import ChatService
from app.agent.graph import agent_graph


router = APIRouter(prefix="/api", tags=["chat"])


async def generate_sse_response(
    db: Session,
    user_id: int,
    message: str,
    conversation_id: int,
    filter_pref: str = None
) -> AsyncGenerator[str, None]:
    """
    Generate SSE stream for agent response.
    
    This function:
    1. Stores the user message
    2. Runs the agent graph
    3. Streams response tokens
    4. Stores the agent response
    5. Sends source metadata
    """
    try:
        print(f"[SSE] Starting response generation for user {user_id}")
        print(f"[SSE] Message: {message}")
        print(f"[SSE] Conversation ID: {conversation_id}")
        
        # Store user message
        ChatService.store_message(
            db=db,
            conversation_id=conversation_id,
            role="user",
            content=message,
            sources=[]
        )
        print("[SSE] User message stored")
        
        # Prepare agent state
        initial_state = {
            "query": message,
            "user_id": user_id,
            "filter": filter_pref,
            "selected_tools": [],
            "tool_results": {},
            "final_response": "",
            "sources": []
        }
        
        print("[SSE] Running agent graph...")
        # Execute the graph
        final_state = await asyncio.to_thread(agent_graph.invoke, initial_state)
        print(f"[SSE] Agent graph completed. Final state keys: {final_state.keys()}")
        
        # Get the final response and sources
        final_response = final_state.get("final_response", "")
        sources = final_state.get("sources", [])
        
        print(f"[SSE] Final response length: {len(final_response)}")
        print(f"[SSE] Number of sources: {len(sources)}")
        
        # Stream the response token by token
        # Simulate token streaming by splitting the response
        words = final_response.split()
        for i, word in enumerate(words):
            token = word + (" " if i < len(words) - 1 else "")
            
            # Send token as SSE event - use 'data' key instead of 'content'
            yield f"data: {json.dumps({'type': 'token', 'data': token})}\n\n"
            
            # Small delay to simulate streaming
            await asyncio.sleep(0.01)
        
        print("[SSE] Finished streaming tokens")
        
        # Store agent response
        ChatService.store_message(
            db=db,
            conversation_id=conversation_id,
            role="assistant",
            content=final_response,
            sources=sources
        )
        print("[SSE] Assistant message stored")
        
        # Send sources metadata
        yield f"data: {json.dumps({'type': 'sources', 'sources': sources})}\n\n"
        
        # Send completion event
        yield f"data: {json.dumps({'type': 'done'})}\n\n"
        print("[SSE] Response generation complete")
        
    except Exception as e:
        # Send error event - use 'error' key instead of 'message'
        error_message = f"Error processing request: {str(e)}"
        print(f"[SSE ERROR] {error_message}")
        print(f"[SSE ERROR] Traceback: {traceback.format_exc()}")
        yield f"data: {json.dumps({'type': 'error', 'error': error_message})}\n\n"


@router.post("/chat")
async def chat(
    request: MessageCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Handle chat messages with SSE streaming.
    
    This endpoint:
    - Validates JWT token and extracts user_id
    - Creates or uses existing conversation
    - Passes message to LangGraph agent
    - Streams response tokens via SSE
    - Stores messages in database
    - Returns source metadata
    """
    try:
        print(f"\n[CHAT] New chat request from user {current_user.id}")
        print(f"[CHAT] Message: {request.message}")
        print(f"[CHAT] Conversation ID: {request.conversation_id}")
        print(f"[CHAT] Filter: {request.filter}")
        
        # Get or create conversation
        conversation_id = request.conversation_id
        is_new_conversation = False
        
        if not conversation_id:
            # Create new conversation with truncated first message as title
            # Take first 35 characters of the message
            title = request.message[:35].strip()
            if len(request.message) > 35:
                title = title + "..."
            
            conversation = ChatService.create_conversation(
                db=db,
                user_id=current_user.id,
                title=title
            )
            conversation_id = conversation.id
            is_new_conversation = True
            print(f"[CHAT] Created new conversation {conversation_id} with title: {title}")
        
        # Return SSE stream
        return StreamingResponse(
            generate_sse_response(
                db=db,
                user_id=current_user.id,
                message=request.message,
                conversation_id=conversation_id,
                filter_pref=request.filter
            ),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "X-Accel-Buffering": "no",
                "X-Conversation-Id": str(conversation_id)
            }
        )
        
    except Exception as e:
        print(f"[CHAT ERROR] {str(e)}")
        print(f"[CHAT ERROR] Traceback: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=str(e))
