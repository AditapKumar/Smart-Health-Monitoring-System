from fastapi import APIRouter, HTTPException, Depends
from typing import List
from app.core import get_admin
from app.services.database import (
    get_all_users,
    get_users_by_role,
    promote_user_to_consultant,
    promote_user_to_admin,
    demote_user_to_patient,
    get_user_by_id,
    get_consultant_connections,
)

router = APIRouter(prefix="/api/admin", tags=["Admin"])


@router.get("/users")
async def list_all_users(current_user: dict = Depends(get_admin)):
    """Get all users with role-based grouping"""
    users = await get_all_users()
    
    patients = []
    consultants = []
    admins = []
    
    for user in users:
        user_data = {
            "id": str(user["_id"]),
            "username": user["username"],
            "email": user["email"],
            "role": user["role"],
            "created_at": user.get("created_at"),
        }
        
        if user["role"] == "patient":
            patients.append(user_data)
        elif user["role"] == "consultant":
            consultants.append(user_data)
        elif user["role"] == "admin":
            admins.append(user_data)
    
    return {
        "patients": patients,
        "consultants": consultants,
        "admins": admins,
        "summary": {
            "total_users": len(users),
            "total_patients": len(patients),
            "total_consultants": len(consultants),
            "total_admins": len(admins),
        }
    }


@router.get("/users/by-role/{role}")
async def get_users_by_role_endpoint(
    role: str,
    current_user: dict = Depends(get_admin)
):
    """Get all users by role"""
    if role not in ["patient", "consultant", "admin"]:
        raise HTTPException(status_code=400, detail="Invalid role")
    
    users = await get_users_by_role(role)
    
    return [
        {
            "id": str(user["_id"]),
            "username": user["username"],
            "email": user["email"],
            "role": user["role"],
            "created_at": user.get("created_at"),
        }
        for user in users
    ]


@router.post("/promote-consultant/{user_id}")
async def promote_to_consultant(
    user_id: str,
    current_user: dict = Depends(get_admin)
):
    """Promote user to consultant"""
    # Verify user exists
    user = await get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    if user["role"] == "consultant":
        raise HTTPException(status_code=400, detail="User is already a consultant")
    
    # Promote user
    success = await promote_user_to_consultant(user_id)
    
    if not success:
        raise HTTPException(status_code=500, detail="Failed to promote user")
    
    return {
        "user_id": user_id,
        "new_role": "consultant",
        "msg": f"User {user.get('username')} promoted to consultant"
    }


@router.post("/promote-admin/{user_id}")
async def promote_to_admin(
    user_id: str,
    current_user: dict = Depends(get_admin)
):
    """Promote user to admin"""
    # Verify user exists
    user = await get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    if user["role"] == "admin":
        raise HTTPException(status_code=400, detail="User is already an admin")
    
    # Promote user
    success = await promote_user_to_admin(user_id)
    
    if not success:
        raise HTTPException(status_code=500, detail="Failed to promote user")
    
    return {
        "user_id": user_id,
        "new_role": "admin",
        "msg": f"User {user.get('username')} promoted to admin"
    }


@router.post("/demote-patient/{user_id}")
async def demote_to_patient(
    user_id: str,
    current_user: dict = Depends(get_admin)
):
    """Demote user to patient"""
    # Verify user exists
    user = await get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    if user["role"] == "patient":
        raise HTTPException(status_code=400, detail="User is already a patient")
    
    # Demote user
    success = await demote_user_to_patient(user_id)
    
    if not success:
        raise HTTPException(status_code=500, detail="Failed to demote user")
    
    return {
        "user_id": user_id,
        "new_role": "patient",
        "msg": f"User {user.get('username')} demoted to patient"
    }


@router.get("/system-stats")
async def get_system_stats(current_user: dict = Depends(get_admin)):
    """Get system overview statistics"""
    users = await get_all_users()
    
    total_users = len(users)
    total_patients = sum(1 for u in users if u["role"] == "patient")
    total_consultants = sum(1 for u in users if u["role"] == "consultant")
    total_admins = sum(1 for u in users if u["role"] == "admin")
    
    # Count active connections
    active_connections_count = 0
    for consultant in [u for u in users if u["role"] == "consultant"]:
        connections = await get_consultant_connections(str(consultant["_id"]))
        active_connections_count += sum(1 for c in connections if c["status"] == "active")
    
    return {
        "total_users": total_users,
        "total_patients": total_patients,
        "total_consultants": total_consultants,
        "total_admins": total_admins,
        "active_connections": active_connections_count,
    }
