"""
Service for managing conversational context and memory
"""
import os
import json
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from database.database import get_db
from models.conversation import ConversationSession, ConversationMemory
from models.user import User

logger = logging.getLogger(__name__)

class ConversationService:
    """Manages conversation context and memory"""
    
    def __init__(self):
        self.max_history_length = 20  # Nombre max de messages dans l'historique
        self.session_timeout = timedelta(hours=2)  # Timeout session inactive
        
    def get_or_create_session(self, discord_id: str) -> ConversationSession:
        """Get active session or create new one"""
        db = next(get_db())
        
        # Find user
        user = db.query(User).filter(User.discord_id == str(discord_id)).first()
        if not user:
            raise ValueError(f"User {discord_id} not found")
        
        # Check for active session
        active_session = db.query(ConversationSession).filter(
            ConversationSession.user_id == user.id,
            ConversationSession.is_active == True
        ).first()
        
        # Check if session is timed out
        if active_session:
            timeout_threshold = datetime.utcnow() - self.session_timeout
            if active_session.last_updated and active_session.last_updated < timeout_threshold:
                # Session expired, create new one
                active_session.is_active = False
                db.commit()
                return self._create_new_session(db, user)
            return active_session
        
        # Create new session
        return self._create_new_session(db, user)
    
    def _create_new_session(self, db, user: User) -> ConversationSession:
        """Create a new conversation session"""
        session = ConversationSession(
            user_id=user.id,
            title="New Career Conversation",
            message_history=[],
            is_active=True,
            message_count=0
        )
        db.add(session)
        db.commit()
        db.refresh(session)
        
        logger.info(f"Created new conversation session for user {user.discord_id}")
        return session
    
    def add_message(self, session_id: int, role: str, content: str) -> None:
        """Add message to session history"""
        db = next(get_db())
        
        session = db.query(ConversationSession).filter(
            ConversationSession.id == session_id
        ).first()
        
        if not session:
            raise ValueError(f"Session {session_id} not found")
        
        # Add message to history
        message = {
            "role": role,  # "user", "assistant", or "system"
            "content": content,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        session.message_history.append(message)
        session.message_count += 1
        session.last_updated = datetime.utcnow()
        
        # Keep history manageable
        if len(session.message_history) > self.max_history_length:
            # Keep first system message and last N messages
            system_messages = [m for m in session.message_history if m["role"] == "system"]
            other_messages = [m for m in session.message_history if m["role"] != "system"]
            
            # Keep system messages + last (max_history_length - system_count) messages
            keep_count = self.max_history_length - len(system_messages)
            session.message_history = system_messages + other_messages[-keep_count:]
        
        db.commit()
    
    def get_conversation_context(self, session_id: int, max_messages: int = 10) -> List[Dict[str, str]]:
        """Get conversation context for LLM"""
        db = next(get_db())
        
        session = db.query(ConversationSession).filter(
            ConversationSession.id == session_id
        ).first()
        
        if not session or not session.message_history:
            return []
        
        # Get last N messages
        messages = session.message_history[-max_messages:]
        
        # Format for LLM
        llm_messages = []
        for msg in messages:
            llm_messages.append({
                "role": msg["role"],
                "content": msg["content"]
            })
        
        return llm_messages
    
    def generate_session_title(self, session_id: int) -> str:
        """Generate a title for the conversation based on first messages"""
        db = next(get_db())
        
        session = db.query(ConversationSession).filter(
            ConversationSession.id == session_id
        ).first()
        
        if not session or len(session.message_history) < 2:
            return "Career Discussion"
        
        # Get first user message to generate title
        first_user_messages = [
            msg["content"] for msg in session.message_history 
            if msg["role"] == "user"
        ][:3]
        
        if first_user_messages:
            first_message = first_user_messages[0]
            if len(first_message) > 50:
                return f"Discussion: {first_message[:50]}..."
            return f"Discussion: {first_message}"
        
        return "Career Development Chat"
    
    def close_session(self, session_id: int) -> None:
        """Close a conversation session"""
        db = next(get_db())
        
        session = db.query(ConversationSession).filter(
            ConversationSession.id == session_id
        ).first()
        
        if session:
            # Generate final title if still default
            if session.title == "New Career Conversation":
                session.title = self.generate_session_title(session_id)
            
            session.is_active = False
            db.commit()
            logger.info(f"Closed session {session_id}")
    
    def get_user_sessions(self, discord_id: str, limit: int = 5) -> List[ConversationSession]:
        """Get user's recent conversation sessions"""
        db = next(get_db())
        
        user = db.query(User).filter(User.discord_id == str(discord_id)).first()
        if not user:
            return []
        
        sessions = db.query(ConversationSession).filter(
            ConversationSession.user_id == user.id
        ).order_by(ConversationSession.last_updated.desc()).limit(limit).all()
        
        return sessions
    
    def store_memory(self, user_id: int, session_id: int, key: str, value: Any) -> None:
        """Store important information in long-term memory"""
        db = next(get_db())
        
        memory = ConversationMemory(
            user_id=user_id,
            session_id=session_id,
            key=key,
            value=value
        )
        
        db.add(memory)
        db.commit()
    
    def get_memories(self, user_id: int, keys: List[str] = None) -> Dict[str, Any]:
        """Get user's conversation memories"""
        db = next(get_db())
        
        query = db.query(ConversationMemory).filter(
            ConversationMemory.user_id == user_id
        )
        
        if keys:
            query = query.filter(ConversationMemory.key.in_(keys))
        
        memories = query.order_by(ConversationMemory.created_at.desc()).all()
        
        result = {}
        for memory in memories:
            result[memory.key] = memory.value
        
        return result