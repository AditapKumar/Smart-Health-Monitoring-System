from fastapi import HTTPException, Header, Depends
from typing import Optional
from .security import decode_token, extract_token_from_header
from app.services.database import get_user_by_id


async def get_current_user(authorization: str = Header(...)):
    """Dependency to get current authenticated user"""
    token = extract_token_from_header(authorization)
    if not token:
        raise HTTPException(status_code=401, detail="Invalid authorization header")
    
    payload = decode_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    
    user_id = payload.get("user_id")
    if not user_id:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    user = await get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return user


async def verify_role(user: dict, required_role: str) -> dict:
    """Verify user has required role"""
    if user.get("role") != required_role:
        raise HTTPException(status_code=403, detail="Insufficient permissions")
    return user


async def get_patient(user: dict = Depends(get_current_user)) -> dict:
    """Get current user if they are a patient"""
    return await verify_role(user, "patient")


async def get_consultant(user: dict = Depends(get_current_user)) -> dict:
    """Get current user if they are a consultant"""
    return await verify_role(user, "consultant")


async def get_admin(user: dict = Depends(get_current_user)) -> dict:
    """Get current user if they are an admin"""
    return await verify_role(user, "admin")
