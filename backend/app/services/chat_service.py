from typing import List
from sqlalchemy.orm import Session
from app.models.conversation import Conversation
from app.models.message import Message as MessageModel


class ChatService:
    @staticmethod
    def create_conversation(db: Session, user_id: int, title: str) -> Conversation:
        """Create a new conversation"""
        conversation = Conversation(user_id=user_id, title=title)
        db.add(conversation)
        db.commit()
        db.refresh(conversation)
        return conversation
    
    @staticmethod
    def update_conversation_title(db: Session, conversation_id: int, title: str) -> None:
        """Update conversation title"""
        conversation = db.query(Conversation).filter(
            Conversation.id == conversation_id
        ).first()
        if conversation:
            conversation.title = title
            db.commit()
    
    @staticmethod
    def cleanup_empty_conversations(db: Session, user_id: int) -> int:
        """Delete all conversations with no messages for a user"""
        from sqlalchemy import select, func
        
        # Find conversations with no messages
        subquery = select(MessageModel.conversation_id).distinct()
        empty_conversations = db.query(Conversation).filter(
            Conversation.user_id == user_id,
            ~Conversation.id.in_(subquery)
        ).all()
        
        count = len(empty_conversations)
        for conv in empty_conversations:
            db.delete(conv)
        
        db.commit()
        return count

    @staticmethod
    def get_conversation_messages(db: Session, conversation_id: int) -> List[MessageModel]:
        """Get all messages for a conversation"""
        return db.query(MessageModel).filter(
            MessageModel.conversation_id == conversation_id
        ).order_by(MessageModel.created_at).all()

    @staticmethod
    def store_message(
        db: Session,
        conversation_id: int,
        role: str,
        content: str,
        sources: list = None
    ) -> MessageModel:
        """Store a message in the database"""
        message = MessageModel(
            conversation_id=conversation_id,
            role=role,
            content=content,
            sources=sources or []
        )
        db.add(message)
        db.commit()
        db.refresh(message)
        return message
