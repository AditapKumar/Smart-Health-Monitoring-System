from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from bson import ObjectId


class Vitals(BaseModel):
    """Vitals database model"""
    id: Optional[str] = Field(default_factory=lambda: str(ObjectId()))
    patient_id: str
    heart_rate: int
    spo2: int  # oxygen saturation
    temperature: float
    timestamp: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        arbitrary_types_allowed = True
