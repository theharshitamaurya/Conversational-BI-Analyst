# utils/memory.py
import uuid
from typing import Dict, List

# Global conversation storage
_conversation_store: Dict[str, List[dict]] = {}

def initialize_memory() -> str:
    """Initialize a session id for conversation memory."""
    session_id = str(uuid.uuid4())
    _conversation_store[session_id] = []
    return session_id

def get_memory(session_id: str) -> List[dict]:
    """Retrieve or create a memory object for session."""
    if session_id not in _conversation_store:
        _conversation_store[session_id] = []
    return _conversation_store[session_id]

def add_message(session_id: str, role: str, content: str):
    """Add a message to the conversation history."""
    if session_id not in _conversation_store:
        _conversation_store[session_id] = []
    _conversation_store[session_id].append({
        "role": role,
        "content": content
    })

def clear_memory(session_id: str):
    """Clear conversation history for a session."""
    if session_id in _conversation_store:
        _conversation_store[session_id] = []

def get_all_sessions() -> List[str]:
    """Get all active session IDs."""
    return list(_conversation_store.keys())
