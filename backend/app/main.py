from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import Optional
import json
from dotenv import load_dotenv

from app.services.agent import AgentService

load_dotenv()

app = FastAPI(title="AI Agent API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

agent_service = AgentService()


class AgentRequest(BaseModel):
    message: str
    conversation_id: Optional[str] = None


class AgentResponse(BaseModel):
    answer: str
    conversation_id: str
    intermediate_steps: list = []


@app.get("/")
async def root():
    return {
        "message": "AI Agent API is running",
        "tools": ["calculator", "search_web", "weather", "run_python"],
        "model": "gpt-4o-mini",
    }


@app.post("/agent/run", response_model=AgentResponse)
async def run_agent(request: AgentRequest):
    """Run the agent once and return the final answer."""
    result = await agent_service.run(
        message=request.message,
        conversation_id=request.conversation_id,
    )
    return result


@app.post("/agent/stream")
async def stream_agent(request: AgentRequest):
    """Stream agent response with intermediate tool usage visible."""
    async def event_stream():
        async for chunk in agent_service.run_stream(
            message=request.message,
            conversation_id=request.conversation_id,
        ):
            yield f"data: {chunk}\n\n"
    return StreamingResponse(event_stream(), media_type="text/event-stream")


@app.get("/conversations")
async def list_conversations():
    """List all conversation threads."""
    return {"conversations": agent_service.get_conversations()}


@app.get("/conversations/{conversation_id}")
async def get_conversation(conversation_id: str):
    """Get a specific conversation's message history."""
    history = agent_service.get_conversation_history(conversation_id)
    return {"conversation_id": conversation_id, "messages": history}


@app.delete("/conversations/{conversation_id}")
async def delete_conversation(conversation_id: str):
    """Delete a conversation."""
    agent_service.delete_conversation(conversation_id)
    return {"message": f"Deleted conversation {conversation_id}"}
