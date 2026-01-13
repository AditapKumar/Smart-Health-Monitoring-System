from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime


class SignupRequest(BaseModel):
    """User signup request"""
    email: EmailStr
    password: str = Field(..., min_length=6)


class LoginRequest(BaseModel):
    """User login request"""
    email: EmailStr
    password: str


class UpdateProfileRequest(BaseModel):
    """Update user profile"""
    height: Optional[float] = None
    weight: Optional[float] = None
    medical_history: Optional[List[str]] = None
    medicines: Optional[List[str]] = None
    allergies: Optional[List[str]] = None
    pre_existing_conditions: Optional[List[str]] = None
    about: Optional[str] = None  # for consultants
    qualifications: Optional[str] = None  # for consultants
    medical_expertise: Optional[str] = None  # for consultants
    specialization: Optional[str] = None  # for consultants
    experience_years: Optional[int] = None  # for consultants


class UserResponse(BaseModel):
    """User response (never expose password_hash)"""
    id: str
    username: str
    email: str
    role: str
    full_name: Optional[str] = None
    height: Optional[float] = None
    weight: Optional[float] = None
    BMI: Optional[float] = None
    medical_history: Optional[List[str]] = []
    medicines: Optional[List[str]] = []
    allergies: Optional[List[str]] = []
    pre_existing_conditions: Optional[List[str]] = []
    about: Optional[str] = None
    qualifications: Optional[str] = None
    medical_expertise: Optional[str] = None
    specialization: Optional[str] = None
    experience_years: Optional[int] = None
    created_at: datetime
