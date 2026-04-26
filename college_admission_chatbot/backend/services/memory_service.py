from typing import Dict, List, Any
from langchain_core.messages import HumanMessage, AIMessage

# In-memory store for session states.
# In a production app, this would be Redis or a Database.
_sessions: Dict[str, Dict[str, Any]] = {}

def get_session(session_id: str) -> Dict[str, Any]:
    """Retrieves or creates a session."""
    if session_id not in _sessions:
        _sessions[session_id] = {
            "chat_history": [],  # List of messages for the Ask Anything mode
            "checklist_state": { # State for the Guided Checklist mode
                "name": None,
                "preferred_state": None,
                "stream": None,
                "entrance_exam": None,
                "preferred_branch": None,
                "marks_percentage": None,
                "category": None,
                "budget": None,
                "completed": False
            }
        }
    return _sessions[session_id]

def add_chat_message(session_id: str, role: str, content: str):
    """Adds a message to the session's chat history."""
    session = get_session(session_id)
    if role == "user":
        session["chat_history"].append(HumanMessage(content=content))
    elif role == "ai":
        session["chat_history"].append(AIMessage(content=content))

def get_chat_history(session_id: str) -> List:
    """Returns the chat history for a session."""
    session = get_session(session_id)
    return session["chat_history"]

def update_checklist_state(session_id: str, updates: Dict[str, Any]):
    """Updates the guided checklist state."""
    session = get_session(session_id)
    for k, v in updates.items():
        if k in session["checklist_state"] and v is not None:
            session["checklist_state"][k] = v

def get_checklist_state(session_id: str) -> Dict[str, Any]:
    """Returns the current guided checklist state."""
    session = get_session(session_id)
    return session["checklist_state"]
