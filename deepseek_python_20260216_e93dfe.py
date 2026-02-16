# backend/main.py
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import asyncio
import json
from datetime import datetime
import uuid

from agents.orchestrator import MathOrchestrator
from models.schemas import ChatRequest, ChatResponse, AgentResponse
from utils.auth import verify_api_key
from config import settings

app = FastAPI(title="AI Linear Algebra Tutor API")

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize orchestrator
orchestrator = MathOrchestrator()

class ChatMessage(BaseModel):
    role: str
    content: str
    timestamp: Optional[datetime] = None

class ChatSession(BaseModel):
    session_id: str
    messages: List[ChatMessage]
    created_at: datetime
    updated_at: datetime

# In-memory session store (use Redis in production)
sessions: Dict[str, ChatSession] = {}

@app.get("/")
async def root():
    return {"message": "AI Linear Algebra Tutor API", "version": "1.0.0"}

@app.post("/api/chat/stream")
async def chat_stream(
    request: ChatRequest,
    api_key: str = Depends(verify_api_key)
):
    """Streaming chat endpoint with agent orchestration"""
    
    async def generate():
        try:
            # Create or get session
            if not request.session_id:
                request.session_id = str(uuid.uuid4())
            
            # Process through orchestrator
            async for chunk in orchestrator.process_message(
                message=request.message,
                session_id=request.session_id,
                context=request.context
            ):
                yield f"data: {json.dumps(chunk)}\n\n"
            
            yield "data: [DONE]\n\n"
            
        except Exception as e:
            yield f"data: {json.dumps({'error': str(e)})}\n\n"
    
    return StreamingResponse(generate(), media_type="text/event-stream")

@app.post("/api/chat")
async def chat(
    request: ChatRequest,
    api_key: str = Depends(verify_api_key)
) -> ChatResponse:
    """Non-streaming chat endpoint"""
    try:
        response = await orchestrator.process_message_sync(
            message=request.message,
            session_id=request.session_id,
            context=request.context
        )
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/sessions/{session_id}")
async def get_session(
    session_id: str,
    api_key: str = Depends(verify_api_key)
) -> ChatSession:
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    return sessions[session_id]

@app.delete("/api/sessions/{session_id}")
async def delete_session(
    session_id: str,
    api_key: str = Depends(verify_api_key)
):
    if session_id in sessions:
        del sessions[session_id]
    return {"message": "Session deleted"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)