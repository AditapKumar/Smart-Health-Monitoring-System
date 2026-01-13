from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from bson import ObjectId


class Connection(BaseModel):
    """Patient-Consultant connection database model"""
    id: Optional[str] = Field(default_factory=lambda: str(ObjectId()))
    patient_id: str
    consultant_id: str
    status: str = "requested"  # requested | active | terminated
    started_at: Optional[datetime] = None
    ended_at: Optional[datetime] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        arbitrary_types_allowed = True
