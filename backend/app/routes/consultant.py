from fastapi import APIRouter, HTTPException, Depends
from typing import List
from app.core import get_consultant
from app.schemas import UserResponse, UpdateProfileRequest, ConnectionResponse
from app.services.database import (
    get_user_by_id,
    update_user,
    get_consultant_connections,
    get_pending_connections,
    get_connection_by_id,
    update_connection_status,
    get_patient_vitals,
    get_recent_chat,
    create_chat_message,
)
from datetime import datetime

router = APIRouter(prefix="/api/consultant", tags=["Consultant"])


@router.get("/me", response_model=UserResponse)
async def get_consultant_profile(current_user: dict = Depends(get_consultant)):
    """Get current consultant profile"""
    return {
        "id": str(current_user["_id"]),
        "username": current_user["username"],
        "email": current_user["email"],
        "role": current_user["role"],
        "full_name": current_user.get("full_name"),
        "about": current_user.get("about"),
        "qualifications": current_user.get("qualifications"),
        "medical_expertise": current_user.get("medical_expertise"),
        "specialization": current_user.get("specialization"),
        "experience_years": current_user.get("experience_years"),
        "created_at": current_user.get("created_at"),
    }


@router.put("/me")
async def update_consultant_profile(
    data: UpdateProfileRequest,
    current_user: dict = Depends(get_consultant)
):
    """Update consultant profile"""
    user_id = str(current_user["_id"])
    
    # Prepare update data
    update_data = {}
    
    if data.about is not None:
        update_data["about"] = data.about
    if data.qualifications is not None:
        update_data["qualifications"] = data.qualifications
    if data.medical_expertise is not None:
        update_data["medical_expertise"] = data.medical_expertise
    if data.specialization is not None:
        update_data["specialization"] = data.specialization
    if data.experience_years is not None:
        update_data["experience_years"] = data.experience_years
    
    # Update in database
    if update_data:
        await update_user(user_id, update_data)
    
    return {"message": "Profile updated successfully"}


@router.get("/pending-requests")
async def get_pending_requests(current_user: dict = Depends(get_consultant)):
    """Get pending connection requests for consultant"""
    consultant_id = str(current_user["_id"])
    connections = await get_pending_connections(consultant_id)
    
    pending_requests = []
    for conn in connections:
        patient = await get_user_by_id(conn["patient_id"])
        if patient:
            pending_requests.append({
                "connection_id": str(conn["_id"]),
                "patient_id": conn["patient_id"],
                "patient_username": patient.get("username"),
                "patient_email": patient.get("email"),
                "created_at": conn.get("created_at"),
            })
    
    return pending_requests


@router.post("/accept-connection/{connection_id}")
async def accept_connection(
    connection_id: str,
    current_user: dict = Depends(get_consultant)
):
    """Accept a pending connection request"""
    consultant_id = str(current_user["_id"])
    
    # Get connection
    conn = await get_connection_by_id(connection_id)
    if not conn:
        raise HTTPException(status_code=404, detail="Connection not found")
    
    # Verify consultant is authorized
    if conn["consultant_id"] != consultant_id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    # Check status
    if conn["status"] != "requested":
        raise HTTPException(status_code=400, detail="Connection already processed")
    
    # Update connection status
    success = await update_connection_status(connection_id, "active")
    
    if not success:
        raise HTTPException(status_code=500, detail="Failed to accept connection")
    
    return {
        "connection_id": connection_id,
        "status": "active",
        "msg": "Connection accepted"
    }


@router.post("/reject-connection/{connection_id}")
async def reject_connection(
    connection_id: str,
    current_user: dict = Depends(get_consultant)
):
    """Reject a pending connection request"""
    consultant_id = str(current_user["_id"])
    
    # Get connection
    conn = await get_connection_by_id(connection_id)
    if not conn:
        raise HTTPException(status_code=404, detail="Connection not found")
    
    # Verify consultant is authorized
    if conn["consultant_id"] != consultant_id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    # Check status
    if conn["status"] != "requested":
        raise HTTPException(status_code=400, detail="Connection already processed")
    
    # Update connection status to terminated
    success = await update_connection_status(connection_id, "terminated")
    
    if not success:
        raise HTTPException(status_code=500, detail="Failed to reject connection")
    
    return {
        "connection_id": connection_id,
        "status": "terminated",
        "msg": "Connection rejected"
    }


@router.get("/connections", response_model=List[ConnectionResponse])
async def get_consultant_connections_endpoint(
    current_user: dict = Depends(get_consultant)
):
    """Get all connections for consultant"""
    consultant_id = str(current_user["_id"])
    connections = await get_consultant_connections(consultant_id)
    
    return [
        {
            "id": str(c["_id"]),
            "patient_id": c["patient_id"],
            "consultant_id": c["consultant_id"],
            "status": c["status"],
            "started_at": c.get("started_at"),
            "ended_at": c.get("ended_at"),
            "created_at": c.get("created_at"),
        }
        for c in connections
    ]


@router.get("/patient/{connection_id}/profile")
async def get_patient_profile(
    connection_id: str,
    current_user: dict = Depends(get_consultant)
):
    """
    Get patient profile (only accessible if connection is active)
    """
    consultant_id = str(current_user["_id"])
    
    # Get connection
    conn = await get_connection_by_id(connection_id)
    if not conn:
        raise HTTPException(status_code=404, detail="Connection not found")
    
    # Verify consultant is authorized and connection is active
    if conn["consultant_id"] != consultant_id or conn["status"] != "active":
        raise HTTPException(status_code=403, detail="Access denied")
    
    # Get patient
    patient = await get_user_by_id(conn["patient_id"])
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    return {
        "id": str(patient["_id"]),
        "username": patient["username"],
        "email": patient["email"],
        "height": patient.get("height"),
        "weight": patient.get("weight"),
        "BMI": patient.get("BMI"),
        "medical_history": patient.get("medical_history", []),
        "medicines": patient.get("medicines", []),
        "allergies": patient.get("allergies", []),
        "pre_existing_conditions": patient.get("pre_existing_conditions", []),
    }


@router.get("/patient/{connection_id}/vitals")
async def get_patient_vitals_endpoint(
    connection_id: str,
    limit: int = 50,
    current_user: dict = Depends(get_consultant)
):
    """
    Get patient's vitals (only accessible if connection is active)
    """
    consultant_id = str(current_user["_id"])
    
    # Get connection
    conn = await get_connection_by_id(connection_id)
    if not conn:
        raise HTTPException(status_code=404, detail="Connection not found")
    
    # Verify consultant is authorized and connection is active
    if conn["consultant_id"] != consultant_id or conn["status"] != "active":
        raise HTTPException(status_code=403, detail="Access denied")
    
    # Get patient vitals
    vitals = await get_patient_vitals(conn["patient_id"], limit=limit)
    
    return [
        {
            "heart_rate": v["heart_rate"],
            "spo2": v["spo2"],
            "temperature": v["temperature"],
            "timestamp": v["timestamp"]
        }
        for v in vitals
    ]


@router.post("/terminate-connection/{connection_id}")
async def terminate_connection(
    connection_id: str,
    current_user: dict = Depends(get_consultant)
):
    """Terminate active connection"""
    consultant_id = str(current_user["_id"])
    
    # Get connection
    conn = await get_connection_by_id(connection_id)
    if not conn:
        raise HTTPException(status_code=404, detail="Connection not found")
    
    # Verify consultant is authorized
    if conn["consultant_id"] != consultant_id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    # Check status
    if conn["status"] != "active":
        raise HTTPException(status_code=400, detail="Connection is not active")
    
    # Update connection status
    from app.services.database import terminate_connection
    success = await terminate_connection(connection_id)
    
    if not success:
        raise HTTPException(status_code=500, detail="Failed to terminate connection")
    
    return {
        "connection_id": connection_id,
        "status": "terminated",
        "msg": "Connection terminated"
    }
