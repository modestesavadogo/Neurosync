"""
Scenario and results models
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, JSON, ForeignKey, Float
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from database.database_base import Base

class Scenario(Base):
    __tablename__ = "scenarios"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Scenario data
    title = Column(String)
    description = Column(Text)
    domain = Column(String)
    difficulty = Column(String)  # easy, medium, hard
    scenario_type = Column(String)  # problem_solving, decision_making, etc.
    expected_skills = Column(JSON)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class ScenarioResult(Base):
    __tablename__ = "scenario_results"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    scenario_id = Column(Integer, ForeignKey("scenarios.id"))
    
    # User response
    user_answer = Column(Text)
    evaluation = Column(JSON)  # Scores and feedback
    scores = Column(JSON)  # technical, creativity, communication, etc.
    
    completed_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    user = relationship("User", back_populates="scenarios")