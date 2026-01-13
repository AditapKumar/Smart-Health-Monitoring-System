from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from bson import ObjectId


class ChatMessage(BaseModel):
    """Chat message database model"""
    id: Optional[str] = Field(default_factory=lambda: str(ObjectId()))
    connection_id: str
    sender_id: str
    sender_role: str  # patient | consultant
    message: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        arbitrary_types_allowed = True
