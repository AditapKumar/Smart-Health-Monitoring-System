from fastapi import APIRouter, HTTPException
from app.schemas import SignupRequest, LoginRequest
from app.core import hash_password, create_access_token, verify_password
from app.services.database import (
    get_user_by_email,
    create_user,
    get_user_by_username,
)
from datetime import datetime
import secrets

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


def generate_username() -> str:
    """Generate a unique username"""
    # Format: user_<timestamp>_<random>
    timestamp = int(datetime.utcnow().timestamp())
    random_suffix = secrets.token_hex(4)
    return f"user_{timestamp}_{random_suffix}"


@router.post("/signup")
async def signup(data: SignupRequest):
    """
    Register a new user (patient by default)
    
    Returns:
        - access_token: JWT token for authentication
        - token_type: Bearer
        - username: Auto-generated username
        - role: User role (patient)
    """
    # Check if email already exists
    existing_user = await get_user_by_email(data.email)
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Generate unique username
    username = generate_username()
    
    # Create new user
    user_data = {
        "username": username,
        "email": data.email,
        "password_hash": hash_password(data.password),
        "role": "patient",  # Default role
        "height": None,
        "weight": None,
        "BMI": None,
        "medical_history": [],
        "medicines": [],
        "allergies": [],
        "pre_existing_conditions": [],
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    }
    
    user_id = await create_user(user_data)
    
    # Create token
    token = create_access_token({"user_id": user_id, "role": "patient"})
    
    return {
        "access_token": token,
        "token_type": "bearer",
        "username": username,
        "role": "patient"
    }


@router.post("/login")
async def login(data: LoginRequest):
    """
    Authenticate user and return JWT token
    
    Returns:
        - access_token: JWT token for authentication
        - token_type: Bearer
        - role: User role
    """
    # Find user by email
    user = await get_user_by_email(data.email)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    # Verify password
    if not verify_password(data.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    # Create token
    token = create_access_token({
        "user_id": str(user["_id"]),
        "role": user["role"]
    })
    
    return {
        "access_token": token,
        "token_type": "bearer",
        "role": user["role"]
    }
