from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime
from bson import ObjectId


class PyObjectId(ObjectId):
    """Custom ObjectId for Pydantic"""
    @classmethod
    def __get_validators__(cls):
        yield cls.validate

    @classmethod
    def validate(cls, v):
        if not ObjectId.is_valid(v):
            raise ValueError("Invalid ObjectId")
        return ObjectId(v)


class User(BaseModel):
    """User database model"""
    id: Optional[PyObjectId] = Field(alias="_id", default_factory=ObjectId)
    username: str
    email: EmailStr
    password_hash: str
    role: str = "patient"  # patient | consultant | admin
    
    # Patient fields
    height: Optional[float] = None
    weight: Optional[float] = None
    BMI: Optional[float] = None
    medical_history: Optional[List[str]] = []
    medicines: Optional[List[str]] = []
    allergies: Optional[List[str]] = []
    pre_existing_conditions: Optional[List[str]] = []
    
    # Consultant fields
    about: Optional[str] = None
    qualifications: Optional[str] = None
    medical_expertise: Optional[str] = None
    
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
