import os
from typing import Optional, List
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from pymongo import ASCENDING, DESCENDING
from bson import ObjectId
from datetime import datetime

# Database configuration
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
DB_NAME = os.getenv("DB_NAME", "smart_health")

# Global database instance
client: Optional[AsyncIOMotorClient] = None
db: Optional[AsyncIOMotorDatabase] = None


async def connect_to_mongo():
    """Initialize MongoDB connection and create indexes"""
    global client, db
    client = AsyncIOMotorClient(MONGO_URI)
    db = client[DB_NAME]
    
    # Create indexes for optimal query performance
    await create_indexes()
    print("✓ Connected to MongoDB and created indexes")


async def close_mongo_connection():
    """Close MongoDB connection"""
    global client
    if client:
        client.close()
        print("✓ Closed MongoDB connection")


async def create_indexes():
    """Create all necessary database indexes"""
    # Users collection indexes
    await db.users.create_index("email", unique=True)
    await db.users.create_index("username", unique=True)
    await db.users.create_index("role")
    
    # Vitals collection indexes (time-series)
    await db.vitals.create_index([("patient_id", ASCENDING), ("timestamp", DESCENDING)])
    await db.vitals.create_index("timestamp")
    await db.vitals.create_index("patient_id")
    
    # Connections collection indexes
    await db.connections.create_index("patient_id")
    await db.connections.create_index("consultant_id")
    await db.connections.create_index("status")
    await db.connections.create_index([("patient_id", ASCENDING), ("status", ASCENDING)])
    
    # Chat collection indexes
    await db.chat.create_index("connection_id")
    await db.chat.create_index([("connection_id", ASCENDING), ("timestamp", DESCENDING)])
    await db.chat.create_index("sender_id")


# ==================== USER OPERATIONS ====================
async def create_user(user_data: dict) -> str:
    """Create a new user and return user_id"""
    result = await db.users.insert_one(user_data)
    return str(result.inserted_id)


async def get_user_by_id(user_id: str) -> Optional[dict]:
    """Get user by ID"""
    try:
        return await db.users.find_one({"_id": ObjectId(user_id)})
    except:
        return None


async def get_user_by_email(email: str) -> Optional[dict]:
    """Get user by email"""
    return await db.users.find_one({"email": email})


async def get_user_by_username(username: str) -> Optional[dict]:
    """Get user by username"""
    return await db.users.find_one({"username": username})


async def update_user(user_id: str, update_data: dict) -> bool:
    """Update user data"""
    update_data["updated_at"] = datetime.utcnow()
    result = await db.users.update_one(
        {"_id": ObjectId(user_id)},
        {"$set": update_data}
    )
    return result.modified_count > 0


async def get_all_users() -> List[dict]:
    """Get all users"""
    return await db.users.find().to_list(length=None)


async def get_users_by_role(role: str) -> List[dict]:
    """Get all users with specific role"""
    return await db.users.find({"role": role}).to_list(length=None)


async def promote_user_to_consultant(user_id: str) -> bool:
    """Promote user to consultant"""
    return await update_user(user_id, {"role": "consultant"})


async def promote_user_to_admin(user_id: str) -> bool:
    """Promote user to admin"""
    return await update_user(user_id, {"role": "admin"})


async def demote_user_to_patient(user_id: str) -> bool:
    """Demote user to patient"""
    return await update_user(user_id, {"role": "patient"})


# ==================== VITALS OPERATIONS ====================
async def create_vitals(vitals_data: dict) -> str:
    """Create vitals record"""
    result = await db.vitals.insert_one(vitals_data)
    return str(result.inserted_id)


async def get_patient_vitals(patient_id: str, limit: int = 100) -> List[dict]:
    """Get latest vitals for a patient"""
    return await db.vitals.find(
        {"patient_id": patient_id}
    ).sort("timestamp", DESCENDING).limit(limit).to_list(length=None)


async def get_patient_vitals_in_range(
    patient_id: str, start_time: datetime, end_time: datetime
) -> List[dict]:
    """Get vitals within a time range"""
    return await db.vitals.find({
        "patient_id": patient_id,
        "timestamp": {"$gte": start_time, "$lte": end_time}
    }).sort("timestamp", ASCENDING).to_list(length=None)


# ==================== CONNECTION OPERATIONS ====================
async def create_connection(connection_data: dict) -> str:
    """Create patient-consultant connection"""
    result = await db.connections.insert_one(connection_data)
    return str(result.inserted_id)


async def get_connection_by_id(connection_id: str) -> Optional[dict]:
    """Get connection by ID"""
    try:
        return await db.connections.find_one({"_id": ObjectId(connection_id)})
    except:
        return None


async def get_active_connection(patient_id: str) -> Optional[dict]:
    """Get active connection for a patient"""
    return await db.connections.find_one({
        "patient_id": patient_id,
        "status": "active"
    })


async def get_patient_connections(patient_id: str) -> List[dict]:
    """Get all connections for a patient"""
    return await db.connections.find(
        {"patient_id": patient_id}
    ).sort("created_at", DESCENDING).to_list(length=None)


async def get_consultant_connections(consultant_id: str) -> List[dict]:
    """Get all connections for a consultant"""
    return await db.connections.find(
        {"consultant_id": consultant_id}
    ).sort("created_at", DESCENDING).to_list(length=None)


async def get_pending_connections(consultant_id: str) -> List[dict]:
    """Get pending connection requests for a consultant"""
    return await db.connections.find({
        "consultant_id": consultant_id,
        "status": "requested"
    }).sort("created_at", ASCENDING).to_list(length=None)


async def update_connection_status(connection_id: str, status: str, end_time: Optional[datetime] = None) -> bool:
    """Update connection status"""
    update_data = {"status": status}
    if status == "active":
        update_data["started_at"] = datetime.utcnow()
    elif status == "terminated":
        update_data["ended_at"] = end_time or datetime.utcnow()
    
    result = await db.connections.update_one(
        {"_id": ObjectId(connection_id)},
        {"$set": update_data}
    )
    return result.modified_count > 0


async def terminate_connection(connection_id: str) -> bool:
    """Terminate a connection"""
    return await update_connection_status(connection_id, "terminated")


# ==================== CHAT OPERATIONS ====================
async def create_chat_message(message_data: dict) -> str:
    """Create chat message"""
    result = await db.chat.insert_one(message_data)
    return str(result.inserted_id)


async def get_connection_chat(connection_id: str) -> List[dict]:
    """Get all messages for a connection"""
    return await db.chat.find(
        {"connection_id": connection_id}
    ).sort("timestamp", ASCENDING).to_list(length=None)


async def get_recent_chat(connection_id: str, limit: int = 50) -> List[dict]:
    """Get recent messages for a connection"""
    return await db.chat.find(
        {"connection_id": connection_id}
    ).sort("timestamp", DESCENDING).limit(limit).to_list(length=None)
