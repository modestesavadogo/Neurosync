"""
User profile model
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, JSON, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from database.database_base import Base

class Profile(Base):
    __tablename__ = "profiles"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    
    # Profile data
    raw_text = Column(Text)
    extracted_data = Column(JSON)  # JSON with skills, domain, experience
    file_path = Column(String)
    
    # Analysis results
    primary_domain = Column(String)
    skills = Column(JSON)  # List of skills
    experience_level = Column(String)
    job_titles = Column(JSON)
    industry = Column(String)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    user = relationship("User", back_populates="profiles")