from fastapi import APIRouter, HTTPException, Depends
from typing import List
from pydantic import BaseModel
from app.core import get_patient
from app.schemas import UserResponse, UpdateProfileRequest, VitalsResponse
from app.services.database import (
    get_user_by_id,
    update_user,
    get_patient_vitals,
    create_connection,
    get_active_connection,
    get_patient_connections,
    get_users_by_role,
)
from datetime import datetime


# Pydantic model for Ask AI request
class AskAIRequest(BaseModel):
    question: str
    vitals: dict = None


router = APIRouter(prefix="/api/patient", tags=["Patient"])


@router.get("/me", response_model=UserResponse)
async def get_patient_profile(current_user: dict = Depends(get_patient)):
    """Get current patient profile"""
    return {
        "id": str(current_user["_id"]),
        "username": current_user["username"],
        "email": current_user["email"],
        "role": current_user["role"],
        "full_name": current_user.get("full_name"),
        "height": current_user.get("height"),
        "weight": current_user.get("weight"),
        "BMI": current_user.get("BMI"),
        "medical_history": current_user.get("medical_history", []),
        "medicines": current_user.get("medicines", []),
        "allergies": current_user.get("allergies", []),
        "pre_existing_conditions": current_user.get("pre_existing_conditions", []),
        "created_at": current_user.get("created_at"),
    }


@router.put("/me")
async def update_patient_profile(
    data: UpdateProfileRequest,
    current_user: dict = Depends(get_patient)
):
    """Update patient health profile"""
    user_id = str(current_user["_id"])
    
    # Prepare update data
    update_data = {}
    
    # Update health metrics
    if data.height is not None:
        update_data["height"] = data.height
    if data.weight is not None:
        update_data["weight"] = data.weight
    
    # Calculate BMI if height and weight are provided
    height = data.height or current_user.get("height")
    weight = data.weight or current_user.get("weight")
    if height and weight:
        bmi = round(weight / ((height / 100) ** 2), 2)
        update_data["BMI"] = bmi
    
    # Update medical information
    if data.medical_history is not None:
        update_data["medical_history"] = data.medical_history
    if data.medicines is not None:
        update_data["medicines"] = data.medicines
    if data.allergies is not None:
        update_data["allergies"] = data.allergies
    if data.pre_existing_conditions is not None:
        update_data["pre_existing_conditions"] = data.pre_existing_conditions
    
    # Update user
    success = await update_user(user_id, update_data)
    
    if not success:
        raise HTTPException(status_code=500, detail="Failed to update profile")
    
    return {"msg": "Profile updated successfully"}


@router.get("/vitals", response_model=List[VitalsResponse])
async def get_patient_vitals_endpoint(
    limit: int = 50,
    current_user: dict = Depends(get_patient)
):
    """Get patient's vital signs history"""
    patient_id = str(current_user["_id"])
    vitals = await get_patient_vitals(patient_id, limit=limit)
    
    return [
        {
            "heart_rate": v["heart_rate"],
            "spo2": v["spo2"],
            "temperature": v["temperature"],
            "timestamp": v["timestamp"]
        }
        for v in vitals
    ]


@router.get("/available-consultants")
async def get_available_consultants(current_user: dict = Depends(get_patient)):
    """Get list of available consultants"""
    consultants = await get_users_by_role("consultant")
    
    return [
        {
            "id": str(c["_id"]),
            "username": c["username"],
            "about": c.get("about"),
            "qualifications": c.get("qualifications"),
            "medical_expertise": c.get("medical_expertise"),
        }
        for c in consultants
    ]


@router.post("/request-connection/{consultant_id}")
async def request_connection(
    consultant_id: str,
    current_user: dict = Depends(get_patient)
):
    """
    Request connection with a consultant
    
    Automatically terminates existing active connection if any.
    """
    patient_id = str(current_user["_id"])
    
    # Check if consultant exists
    consultant = await get_user_by_id(consultant_id)
    if not consultant or consultant["role"] != "consultant":
        raise HTTPException(status_code=404, detail="Consultant not found")
    
    # Terminate old active connection
    old_conn = await get_active_connection(patient_id)
    if old_conn:
        from app.services.database import terminate_connection
        await terminate_connection(str(old_conn["_id"]))
    
    # Create new connection
    connection_data = {
        "patient_id": patient_id,
        "consultant_id": consultant_id,
        "status": "requested",
        "started_at": None,
        "ended_at": None,
        "created_at": datetime.utcnow(),
    }
    
    conn_id = await create_connection(connection_data)
    
    return {
        "connection_id": conn_id,
        "status": "requested",
        "msg": "Connection request sent"
    }


@router.get("/connections")
async def get_patient_connections_endpoint(
    current_user: dict = Depends(get_patient)
):
    """Get all connections (past and current) for patient"""
    patient_id = str(current_user["_id"])
    connections = await get_patient_connections(patient_id)
    
    return [
        {
            "id": str(c["_id"]),
            "consultant_id": c["consultant_id"],
            "status": c["status"],
            "started_at": c.get("started_at"),
            "ended_at": c.get("ended_at"),
            "created_at": c.get("created_at"),
        }
        for c in connections
    ]


@router.get("/active-connection")
async def get_active_connection_endpoint(
    current_user: dict = Depends(get_patient)
):
    """Get patient's active connection (if any)"""
    patient_id = str(current_user["_id"])
    conn = await get_active_connection(patient_id)
    
    if not conn:
        raise HTTPException(status_code=404, detail="No active connection")
    
    # Get consultant details
    consultant = await get_user_by_id(conn["consultant_id"])
    
    return {
        "connection_id": str(conn["_id"]),
        "consultant_id": conn["consultant_id"],
        "consultant_username": consultant.get("username"),
        "consultant": {
            "full_name": consultant.get("full_name"),
            "specialization": consultant.get("specialization"),
        },
        "status": conn["status"],
        "started_at": conn.get("started_at"),
    }


@router.post("/ask-ai")
async def ask_ai(request: AskAIRequest, current_user: dict = Depends(get_patient)):
    """
    Ask the health AI assistant a question based on patient's vitals.
    This is a simple implementation that provides health-related insights.
    """
    question = request.question
    vitals = request.vitals or {}
    
    # Build context from vitals
    vitals_context = ""
    if vitals:
        if vitals.get("heart_rate"):
            vitals_context += f"Heart Rate: {vitals['heart_rate']} bpm. "
        if vitals.get("spo2"):
            vitals_context += f"Blood Oxygen (SpO2): {vitals['spo2']}%. "
        if vitals.get("temperature"):
            vitals_context += f"Temperature: {vitals['temperature']}°C. "
        if vitals.get("height") and vitals.get("weight"):
            height_m = vitals["height"] / 100
            bmi = vitals["weight"] / (height_m ** 2)
            vitals_context += f"BMI: {bmi:.1f}. "
    
    # Simple rule-based health suggestions (can be enhanced with real AI)
    answer = f"Based on your health data{' and vitals' if vitals_context else ''}:\n\n"
    
    # Add vitals-based responses
    if vitals_context:
        answer += f"Your Current Vitals: {vitals_context}\n\n"
        
        # Heart Rate guidance
        if vitals.get("heart_rate"):
            hr = vitals["heart_rate"]
            if hr < 60:
                answer += "• Your heart rate is lower than typical resting rate (60-100 bpm). Consider consulting your doctor if this is unusual for you.\n"
            elif hr > 100:
                answer += "• Your heart rate is elevated. Try relaxation techniques and ensure you're well-rested.\n"
            else:
                answer += "• Your heart rate is in a healthy range.\n"
        
        # SpO2 guidance
        if vitals.get("spo2"):
            spo2 = vitals["spo2"]
            if spo2 < 95:
                answer += "• Your blood oxygen level is slightly low. Ensure proper ventilation and consider consulting a doctor.\n"
            elif spo2 >= 95:
                answer += "• Your blood oxygen level is healthy.\n"
        
        # Temperature guidance
        if vitals.get("temperature"):
            temp = vitals["temperature"]
            if temp < 36.1:
                answer += "• Your temperature is slightly low. Stay warm and ensure you're not hypothermic.\n"
            elif temp > 37.5:
                answer += "• You have a slight fever. Rest and stay hydrated. Consult a doctor if it persists.\n"
            else:
                answer += "• Your temperature is normal.\n"
        
        # BMI guidance
        if vitals.get("height") and vitals.get("weight"):
            height_m = vitals["height"] / 100
            bmi = vitals["weight"] / (height_m ** 2)
            answer += "\n"
            if bmi < 18.5:
                answer += "• Your BMI is in the Underweight range. Consider increasing nutritious calorie intake.\n"
            elif bmi < 25:
                answer += "• Your BMI is in the Healthy Weight range. Continue your current lifestyle.\n"
            elif bmi < 30:
                answer += "• Your BMI is in the Overweight range. Consider regular exercise and balanced nutrition.\n"
            else:
                answer += "• Your BMI is in the Obese range. Consult your doctor for a personalized health plan.\n"
    
    # General health advice based on question
    answer += f"\nRegarding your question: {question}\n"
    answer += "• Please remember: I'm an AI assistant and can provide general health information only.\n"
    answer += "• For personalized medical advice, always consult with your consultant or healthcare provider.\n"
    answer += "• If you have an active consultant, they can provide more detailed guidance based on your complete medical history.\n"
    
    return {"answer": answer}
