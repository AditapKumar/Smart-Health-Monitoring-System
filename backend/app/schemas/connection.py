from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class ConnectionResponse(BaseModel):
    """Connection response for API"""
    id: str
    patient_id: str
    consultant_id: str
    status: str
    started_at: Optional[datetime] = None
    ended_at: Optional[datetime] = None
    created_at: datetime
