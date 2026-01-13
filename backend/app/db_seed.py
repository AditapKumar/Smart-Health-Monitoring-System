"""Database seeding script with dummy data"""
import asyncio
from datetime import datetime, timedelta
from bson import ObjectId
from app.core.security import hash_password


async def seed_database(db):
    """Seed database with dummy data on startup"""
    try:
        # Check if data already exists
        existing_users = await db.users.count_documents({})
        if existing_users > 0:
            print("✓ Database already seeded, skipping...")
            return
        
        print("🌱 Seeding database with dummy data...")
        
        # Create users
        users = await create_dummy_users(db)
        patient_ids = users['patients']
        consultant_ids = users['consultants']
        admin_id = users['admin']
        
        # Create vitals data
        await create_dummy_vitals(db, patient_ids)
        
        # Create connections
        connection_ids = await create_dummy_connections(db, patient_ids, consultant_ids)
        
        # Create chat messages
        await create_dummy_chat(db, connection_ids)
        
        print(f"✓ Database seeded successfully!")
        print(f"  - Created {len(patient_ids)} patients")
        print(f"  - Created {len(consultant_ids)} consultants")
        print(f"  - Created 1 admin")
        print(f"  - Created {len(connection_ids)} connections")
        print(f"✓ Sample data ready to use!")
        
    except Exception as e:
        print(f"✗ Error seeding database: {str(e)}")
        import traceback
        traceback.print_exc()


async def create_dummy_users(db) -> dict:
    """Create dummy user accounts"""
    
    # Patients
    patients = [
        {
            "username": "patient_john",
            "email": "patient@example.com",
            "password_hash": hash_password("password123"),
            "role": "patient",
            "height": 175.0,
            "weight": 70.0,
            "BMI": 22.86,
            "medical_history": ["Hypertension"],
            "medicines": ["Lisinopril 10mg"],
            "allergies": ["Penicillin"],
            "pre_existing_conditions": ["Type 2 Diabetes"],
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
        },
        {
            "username": "patient_sarah",
            "email": "sarah@example.com",
            "password_hash": hash_password("password123"),
            "role": "patient",
            "height": 165.0,
            "weight": 60.0,
            "BMI": 22.04,
            "medical_history": ["Asthma"],
            "medicines": ["Albuterol inhaler"],
            "allergies": ["NSAIDs"],
            "pre_existing_conditions": ["Asthma"],
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
        },
        {
            "username": "patient_mike",
            "email": "mike@example.com",
            "password_hash": hash_password("password123"),
            "role": "patient",
            "height": 180.0,
            "weight": 85.0,
            "BMI": 26.23,
            "medical_history": ["Obesity", "Sleep Apnea"],
            "medicines": ["Metformin 500mg"],
            "allergies": [],
            "pre_existing_conditions": ["Obesity"],
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
        },
        {
            "username": "patient_emma",
            "email": "emma@example.com",
            "password_hash": hash_password("password123"),
            "role": "patient",
            "height": 170.0,
            "weight": 65.0,
            "BMI": 22.49,
            "medical_history": [],
            "medicines": [],
            "allergies": ["Latex"],
            "pre_existing_conditions": [],
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
        },
    ]
    
    # Consultants
    consultants = [
        {
            "username": "doctor_rajesh",
            "email": "doctor@example.com",
            "password_hash": hash_password("password123"),
            "role": "consultant",
            "height": 178.0,
            "weight": 75.0,
            "BMI": 23.67,
            "medical_history": [],
            "medicines": [],
            "allergies": [],
            "pre_existing_conditions": [],
            "qualifications": "MD, Cardiology Specialist",
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
        },
        {
            "username": "doctor_priya",
            "email": "priya@example.com",
            "password_hash": hash_password("password123"),
            "role": "consultant",
            "height": 162.0,
            "weight": 58.0,
            "BMI": 22.10,
            "medical_history": [],
            "medicines": [],
            "allergies": [],
            "pre_existing_conditions": [],
            "qualifications": "MD, Respiratory Medicine Specialist",
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
        },
        {
            "username": "doctor_arjun",
            "email": "arjun@example.com",
            "password_hash": hash_password("password123"),
            "role": "consultant",
            "height": 182.0,
            "weight": 80.0,
            "BMI": 24.11,
            "medical_history": [],
            "medicines": [],
            "allergies": [],
            "pre_existing_conditions": [],
            "qualifications": "MD, Endocrinology Specialist",
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
        },
    ]
    
    # Admin
    admin = {
        "username": "admin_system",
        "email": "admin@example.com",
        "password_hash": hash_password("password123"),
        "role": "admin",
        "height": 175.0,
        "weight": 70.0,
        "BMI": 22.86,
        "medical_history": [],
        "medicines": [],
        "allergies": [],
        "pre_existing_conditions": [],
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    }
    
    # Insert users and collect IDs
    patient_results = await db.users.insert_many(patients)
    consultant_results = await db.users.insert_many(consultants)
    admin_result = await db.users.insert_one(admin)
    
    return {
        'patients': [str(id) for id in patient_results.inserted_ids],
        'consultants': [str(id) for id in consultant_results.inserted_ids],
        'admin': str(admin_result.inserted_id),
    }


async def create_dummy_vitals(db, patient_ids: list):
    """Create dummy vitals data for patients"""
    vitals_data = []
    
    for patient_id in patient_ids:
        # Generate vitals for the last 7 days
        for days_ago in range(7):
            for hours_ago in range(24):
                timestamp = datetime.utcnow() - timedelta(days=days_ago, hours=hours_ago)
                
                # Realistic vitals ranges
                vitals_data.append({
                    "patient_id": ObjectId(patient_id),
                    "heart_rate": 60 + (days_ago % 5) * 5,  # Varies by day
                    "spo2": 95 + (days_ago % 3),  # Varies slightly
                    "temperature": 36.8 + (days_ago % 2) * 0.3,  # Varies by day
                    "timestamp": timestamp,
                })
    
    if vitals_data:
        await db.vitals.insert_many(vitals_data)
        print(f"  - Created {len(vitals_data)} vitals records")


async def create_dummy_connections(db, patient_ids: list, consultant_ids: list) -> list:
    """Create dummy patient-consultant connections"""
    connections = [
        {
            "patient_id": ObjectId(patient_ids[0]),
            "consultant_id": ObjectId(consultant_ids[0]),
            "status": "active",
            "started_at": datetime.utcnow() - timedelta(days=5),
            "ended_at": None,
        },
        {
            "patient_id": ObjectId(patient_ids[1]),
            "consultant_id": ObjectId(consultant_ids[1]),
            "status": "active",
            "started_at": datetime.utcnow() - timedelta(days=2),
            "ended_at": None,
        },
        {
            "patient_id": ObjectId(patient_ids[2]),
            "consultant_id": ObjectId(consultant_ids[2]),
            "status": "requested",
            "started_at": datetime.utcnow() - timedelta(hours=3),
            "ended_at": None,
        },
        {
            "patient_id": ObjectId(patient_ids[3]),
            "consultant_id": ObjectId(consultant_ids[0]),
            "status": "requested",
            "started_at": datetime.utcnow() - timedelta(hours=1),
            "ended_at": None,
        },
    ]
    
    results = await db.connections.insert_many(connections)
    return [str(id) for id in results.inserted_ids]


async def create_dummy_chat(db, connection_ids: list):
    """Create dummy chat messages for active connections"""
    chat_messages = []
    
    for connection in await db.connections.find({"status": "active"}).to_list(length=None):
        connection_id = connection["_id"]
        patient_id = connection["patient_id"]
        consultant_id = connection["consultant_id"]
        
        # Create sample conversation
        messages = [
            {
                "connection_id": connection_id,
                "sender_id": patient_id,
                "sender_role": "patient",
                "message": "Hello doctor, I've been experiencing some chest discomfort lately.",
                "timestamp": datetime.utcnow() - timedelta(hours=2),
            },
            {
                "connection_id": connection_id,
                "sender_id": consultant_id,
                "sender_role": "consultant",
                "message": "I see. Can you describe the nature of the discomfort? Is it sharp, dull, or pressure-like?",
                "timestamp": datetime.utcnow() - timedelta(hours=1, minutes=55),
            },
            {
                "connection_id": connection_id,
                "sender_id": patient_id,
                "sender_role": "patient",
                "message": "It's more like a pressure. It happens when I'm stressed.",
                "timestamp": datetime.utcnow() - timedelta(hours=1, minutes=50),
            },
            {
                "connection_id": connection_id,
                "sender_id": consultant_id,
                "sender_role": "consultant",
                "message": "Let's monitor your vitals closely. I'll also recommend some stress management techniques. Keep me updated.",
                "timestamp": datetime.utcnow() - timedelta(hours=1, minutes=45),
            },
            {
                "connection_id": connection_id,
                "sender_id": patient_id,
                "sender_role": "patient",
                "message": "Thank you doctor! I appreciate your help.",
                "timestamp": datetime.utcnow() - timedelta(hours=1, minutes=40),
            },
        ]
        chat_messages.extend(messages)
    
    if chat_messages:
        await db.chat.insert_many(chat_messages)
        print(f"  - Created {len(chat_messages)} chat messages")


async def clear_database(db):
    """Clear all collections - USE WITH CAUTION"""
    await db.users.drop()
    await db.vitals.drop()
    await db.connections.drop()
    await db.chat.drop()
    print("✓ Database cleared")
