from pydantic import BaseModel
from datetime import datetime


class ChatMessageResponse(BaseModel):
    """Chat message response for API"""
    sender_id: str
    sender_role: str
    message: str
    timestamp: datetime


class SendMessageRequest(BaseModel):
    """Request to send a chat message"""
    message: str
