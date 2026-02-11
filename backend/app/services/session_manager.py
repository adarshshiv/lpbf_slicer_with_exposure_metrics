"""
Simple session manager to store STL processors between requests
"""
from typing import Dict, Optional
from app.services.stl_processor import STLProcessor

class SessionManager:
    def __init__(self):
        self._sessions: Dict[str, dict] = {}
    
    def create_session(self, session_id: str, processor: STLProcessor, overhang_data: dict = None):
        """Store a processor instance for a session"""
        self._sessions[session_id] = {
            'processor': processor,
            'overhang': overhang_data or {}
        }
    
    def get_session(self, session_id: str) -> Optional[dict]:
        """Retrieve session data"""
        return self._sessions.get(session_id)
    
    def update_session(self, session_id: str, data: dict):
        """Update session data"""
        if session_id in self._sessions:
            self._sessions[session_id].update(data)
    
    def delete_session(self, session_id: str):
        """Remove a session"""
        if session_id in self._sessions:
            del self._sessions[session_id]
    
    def has_session(self, session_id: str) -> bool:
        """Check if session exists"""
        return session_id in self._sessions

# Global instance
session_manager = SessionManager()
