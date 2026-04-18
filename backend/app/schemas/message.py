from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class MessageCreate(BaseModel):
    message: str
    conversation_id: Optional[int] = None
    filter: Optional[str] = None


class MessageResponse(BaseModel):
    id: int
    role: str
    content: str
    sources: List[dict]
    created_at: datetime

    class Config:
        from_attributes = True
