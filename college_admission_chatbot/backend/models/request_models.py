from pydantic import BaseModel, Field
from typing import Optional, Dict, Any

class ChatRequest(BaseModel):
    """Model for free-text chat queries."""
    session_id: str = Field(..., description="Unique session ID to maintain chat history and memory.")
    query: str = Field(..., description="User's input query.")

class ChecklistRequest(BaseModel):
    """Model for updating checklist answers."""
    session_id: str = Field(..., description="Unique session ID to maintain memory.")
    # The step the user is currently answering or just an entire payload
    # For a robust flow, the frontend sends all current answers
    name: Optional[str] = None
    preferred_state: Optional[str] = None
    stream: Optional[str] = None
    entrance_exam: Optional[str] = None
    preferred_branch: Optional[str] = None
    marks_percentage: Optional[str] = None
    category: Optional[str] = None
    budget: Optional[str] = None
    query: Optional[str] = Field(None, description="The user's response to the checklist agent's question.")
