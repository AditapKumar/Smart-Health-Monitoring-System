from fastapi import APIRouter, HTTPException, Depends
from app.core import get_current_user
from app.schemas import SendMessageRequest, ChatMessageResponse
from app.services.database import (
    get_connection_by_id,
    create_chat_message,
    get_connection_chat,
    get_recent_chat,
)
from datetime import datetime

router = APIRouter(prefix="/api/chat", tags=["Chat"])


@router.post("/{connection_id}/send")
async def send_chat_message(
    connection_id: str,
    data: SendMessageRequest,
    current_user: dict = Depends(get_current_user)
):
    """Send a chat message"""
    user_id = str(current_user["_id"])
    
    # Get connection
    conn = await get_connection_by_id(connection_id)
    if not conn:
        raise HTTPException(status_code=404, detail="Connection not found")
    
    # Verify user is part of connection and it's active
    is_patient = current_user["role"] == "patient" and conn["patient_id"] == user_id
    is_consultant = current_user["role"] == "consultant" and conn["consultant_id"] == user_id
    
    if not (is_patient or is_consultant):
        raise HTTPException(status_code=403, detail="Access denied")
    
    if conn["status"] != "active":
        raise HTTPException(status_code=403, detail="Connection is not active")
    
    # Create message
    message_data = {
        "connection_id": connection_id,
        "sender_id": user_id,
        "sender_role": current_user["role"],
        "message": data.message,
        "timestamp": datetime.utcnow(),
    }
    
    msg_id = await create_chat_message(message_data)
    
    return {
        "message_id": msg_id,
        "status": "sent"
    }


@router.get("/{connection_id}/messages", response_model=list[ChatMessageResponse])
async def get_chat_messages(
    connection_id: str,
    limit: int = 50,
    current_user: dict = Depends(get_current_user)
):
    """Get all chat messages for a connection"""
    user_id = str(current_user["_id"])
    
    # Get connection
    conn = await get_connection_by_id(connection_id)
    if not conn:
        raise HTTPException(status_code=404, detail="Connection not found")
    
    # Verify user is part of connection and it's active
    is_patient = current_user["role"] == "patient" and conn["patient_id"] == user_id
    is_consultant = current_user["role"] == "consultant" and conn["consultant_id"] == user_id
    
    if not (is_patient or is_consultant):
        raise HTTPException(status_code=403, detail="Access denied")
    
    if conn["status"] != "active":
        raise HTTPException(status_code=403, detail="Connection is not active")
    
    # Get messages
    messages = await get_recent_chat(connection_id, limit=limit)
    
    return [
        {
            "sender_id": msg["sender_id"],
            "sender_role": msg["sender_role"],
            "message": msg["message"],
            "timestamp": msg["timestamp"]
        }
        for msg in reversed(messages)  # Return in chronological order
    ]
