from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .base import Base


class Message(Base):
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, index=True)
    conversation_id = Column(Integer, ForeignKey("conversations.id", ondelete="CASCADE"), nullable=False)
    role = Column(String, nullable=False)  # user | assistant
    content = Column(String, nullable=False)
    sources = Column(JSON, nullable=True)  # List of source objects
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationship back to conversation
    conversation = relationship("Conversation", back_populates="messages")
