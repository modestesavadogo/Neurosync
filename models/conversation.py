"""
Conversation models for context management
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, JSON, ForeignKey, Boolean
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from database.database_base import Base  # Important: utiliser database_base, pas database

class ConversationSession(Base):
    __tablename__ = "conversation_sessions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    title = Column(String, default="New Conversation")  # Titre auto-généré
    message_history = Column(JSON, default=list)  # Liste de dicts: [{"role": "user", "content": "..."}, ...]
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    last_updated = Column(DateTime(timezone=True), onupdate=func.now())
    is_active = Column(Boolean, default=True)
    message_count = Column(Integer, default=0)
    
    # Relation
    user = relationship("User", backref="conversations")

class ConversationMemory(Base):
    __tablename__ = "conversation_memories"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    session_id = Column(Integer, ForeignKey("conversation_sessions.id"))
    key = Column(String)  # Ex: "career_goals", "skills_to_learn", "preferences"
    value = Column(JSON)  # Données structurées
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relations
    user = relationship("User")
    session = relationship("ConversationSession")