from pydantic import BaseModel
from typing import List, Optional, Any

class ChatResponse(BaseModel):
    """Model for outgoing chat responses."""
    reply: str
    source_colleges: Optional[List[str]] = None

class ChecklistResponse(BaseModel):
    """Model for outgoing checklist responses."""
    reply: str
    is_complete: bool
    results: Optional[List[Any]] = None
