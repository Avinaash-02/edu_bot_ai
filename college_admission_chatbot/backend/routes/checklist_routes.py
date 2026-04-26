from fastapi import APIRouter, HTTPException
from models.request_models import ChecklistRequest
from models.response_models import ChecklistResponse
from agents.checklist_agent import process_checklist

router = APIRouter()

@router.post("/checklist", response_model=ChecklistResponse)
async def checklist_endpoint(request: ChecklistRequest):
    """
    Endpoint for Guided Checklist mode.
    """
    try:
        # Extract fields to update
        updates = request.dict(exclude_unset=True, exclude_none=True)
        # 'query' or generic text can be mapped to current expected field if needed,
        # but to keep it simple, the frontend passes explicit fields.
        if "session_id" in updates:
            del updates["session_id"]
        if "query" in updates:
            del updates["query"]
            
        result = process_checklist(request.session_id, updates)
        
        # If complete, save the AI's response to the chat memory so follow-up questions work in Chat Mode!
        if result.get("is_complete"):
            from services.memory_service import add_chat_message
            add_chat_message(request.session_id, "ai", result["reply"])
            
        return ChecklistResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
