from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .core import Base

class ChatSession(Base):
    __tablename__ = "chat_sessions"

    id = Column(String, primary_key=True, index=True) # UUID string
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    candidate_name = Column(String, nullable=True)
    candidate_email = Column(String, nullable=True)
    job_role = Column(String, nullable=True)
    resume_summary = Column(Text, nullable=True)
    job_description = Column(Text, nullable=True) # New field for JD matching
    screening_complete = Column(Boolean, default=False)
    
    messages = relationship("ChatMessage", back_populates="session", cascade="all, delete-orphan")

class ChatMessage(Base):
    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String, ForeignKey("chat_sessions.id"))
    role = Column(String) # "user" or "assistant"
    content = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    session = relationship("ChatSession", back_populates="messages")
