from fastapi import APIRouter, HTTPException
from models.request_models import ChatRequest
from models.response_models import ChatResponse
from agents.college_agent import handle_college_query

router = APIRouter()

@router.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    """
    Endpoint for free-text Ask Anything mode.
    """
    try:
        reply, sources = handle_college_query(request.session_id, request.query)
        return ChatResponse(reply=reply, source_colleges=sources)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
