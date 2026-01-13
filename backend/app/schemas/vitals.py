from pydantic import BaseModel
from datetime import datetime


class VitalsResponse(BaseModel):
    """Vitals response for API"""
    heart_rate: int
    spo2: int
    temperature: float
    timestamp: datetime
