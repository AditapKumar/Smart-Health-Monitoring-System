# from fastapi import FastAPI, HTTPException, Depends, Header
# from pydantic import BaseModel, EmailStr, Field
# from typing import Optional, List
# from datetime import datetime, timedelta
# from passlib.context import CryptContext
# from jose import jwt, JWTError
# from pymongo import ASCENDING, DESCENDING
# from pymongo.errors import DuplicateKeyError
# from pymongo import MongoClient
# from pymongo.client_session import ClientSession
# from pymongo import WriteConcern
# from bson import ObjectId
# import random, asyncio, os
# from dotenv import load_dotenv

# load_dotenv()

# # ---------------- CONFIG ----------------
# MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
# DB_NAME = os.getenv("DB_NAME", "smart_health")
# SECRET_KEY = os.getenv("SECRET_KEY", "supersecretkey")
# ALGORITHM = "HS256"
# ACCESS_TOKEN_EXPIRE_MINUTES = 60

# # PyMongo async client

# from pymongo import asyncio as pymongo_async

# client = pymongo_async.AsyncIOMotorClient(MONGO_URI)
# db = client[DB_NAME]

# pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# # ---------------- UTILS ----------------
# def hash_password(password: str):
#     return pwd_context.hash(password)

# def verify_password(password, hashed):
#     return pwd_context.verify(password, hashed)

# def create_token(data: dict, expires_minutes=ACCESS_TOKEN_EXPIRE_MINUTES):
#     to_encode = data.copy()
#     expire = datetime.utcnow() + timedelta(minutes=expires_minutes)
#     to_encode.update({"exp": expire})
#     return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

# def decode_token(token: str):
#     try:
#         return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
#     except JWTError:
#         return None

# # Helper for ObjectId
# class PyObjectId(ObjectId):
#     @classmethod
#     def __get_validators__(cls):
#         yield cls.validate

#     @classmethod
#     def validate(cls, v):
#         if not ObjectId.is_valid(v):
#             raise ValueError("Invalid ObjectId")
#         return ObjectId(v)

# # ---------------- MODELS ----------------
# class User(BaseModel):
#     id: Optional[str] = Field(default_factory=lambda: str(ObjectId()))
#     username: str
#     email: EmailStr
#     password_hash: str
#     role: str = "patient"  # patient | consultant | admin
#     height: Optional[float]
#     weight: Optional[float]
#     BMI: Optional[float]
#     about: Optional[str]  # consultant bio
#     created_at: datetime = Field(default_factory=datetime.utcnow)

# class Vitals(BaseModel):
#     id: Optional[str] = Field(default_factory=lambda: str(ObjectId()))
#     patient_id: str
#     heart_rate: int
#     spo2: int
#     temperature: float
#     timestamp: datetime = Field(default_factory=datetime.utcnow)

# class Connection(BaseModel):
#     id: Optional[str] = Field(default_factory=lambda: str(ObjectId()))
#     patient_id: str
#     consultant_id: str
#     status: str = "requested"  # requested | active | terminated
#     started_at: Optional[datetime]
#     ended_at: Optional[datetime]

# class ChatMessage(BaseModel):
#     id: Optional[str] = Field(default_factory=lambda: str(ObjectId()))
#     connection_id: str
#     sender_id: str
#     sender_role: str
#     message: str
#     timestamp: datetime = Field(default_factory=datetime.utcnow)

# # ---------------- Pydantic Requests ----------------
# class SignupRequest(BaseModel):
#     email: EmailStr
#     password: str

# class LoginRequest(BaseModel):
#     email: EmailStr
#     password: str

# # ---------------- FASTAPI APP ----------------
# app = FastAPI(title="Smart Health Monitoring Platform")

# # ---------------- AUTH ----------------
# async def get_current_user(authorization: str = Header(...)):
#     if not authorization.startswith("Bearer "):
#         raise HTTPException(status_code=401, detail="Invalid auth header")
#     token = authorization.split(" ")[1]
#     payload = decode_token(token)
#     if not payload:
#         raise HTTPException(status_code=401, detail="Invalid token")
#     user = await db.users.find_one({"_id": PyObjectId(payload["user_id"])})
#     if not user:
#         raise HTTPException(status_code=404, detail="User not found")
#     return user

# @app.post("/api/auth/signup")
# async def signup(data: SignupRequest):
#     existing = await db.users.find_one({"email": data.email})
#     if existing:
#         raise HTTPException(status_code=400, detail="Email already registered")
#     username = f"user{int(datetime.utcnow().timestamp())}"
#     user = User(
#         username=username,
#         email=data.email,
#         password_hash=hash_password(data.password)
#     )
#     await db.users.insert_one(user.dict())
#     return {"msg": "User created", "username": username}

# @app.post("/api/auth/login")
# async def login(data: LoginRequest):
#     user = await db.users.find_one({"email": data.email})
#     if not user or not verify_password(data.password, user["password_hash"]):
#         raise HTTPException(status_code=401, detail="Invalid credentials")
#     token = create_token({"user_id": str(user["_id"]), "role": user["role"]})
#     return {"access_token": token, "token_type": "bearer"}

# # ---------------- DASHBOARDS ----------------
# @app.get("/api/patient/me")
# async def patient_me(user=Depends(get_current_user)):
#     if user["role"] != "patient":
#         raise HTTPException(status_code=403)
#     return {
#         "username": user["username"],
#         "email": user["email"],
#         "role": user["role"],
#         "BMI": user.get("BMI"),
#         "height": user.get("height"),
#         "weight": user.get("weight")
#     }

# @app.get("/api/consultant/me")
# async def consultant_me(user=Depends(get_current_user)):
#     if user["role"] != "consultant":
#         raise HTTPException(status_code=403)
#     return {
#         "username": user["username"],
#         "email": user["email"],
#         "role": user["role"],
#         "about": user.get("about")
#     }

# @app.get("/api/admin/users")
# async def admin_users(user=Depends(get_current_user)):
#     if user["role"] != "admin":
#         raise HTTPException(status_code=403)
#     users = []
#     cursor = db.users.find()
#     async for u in cursor:
#         users.append({"id": str(u["_id"]), "username": u["username"], "role": u["role"], "email": u["email"]})
#     return users

# # ---------------- CONNECTIONS ----------------
# @app.post("/api/patient/connect/{consultant_id}")
# async def request_connection(consultant_id: str, user=Depends(get_current_user)):
#     if user["role"] != "patient":
#         raise HTTPException(status_code=403)
#     # Terminate old active connection
#     old = await db.connections.find_one({"patient_id": str(user["_id"]), "status": "active"})
#     if old:
#         await db.connections.update_one({"_id": old["_id"]}, {"$set": {"status": "terminated", "ended_at": datetime.utcnow()}})
#     conn = Connection(patient_id=str(user["_id"]), consultant_id=consultant_id)
#     await db.connections.insert_one(conn.dict())
#     return {"msg": "Connection requested"}

# @app.post("/api/consultant/accept/{connection_id}")
# async def accept_connection(connection_id: str, user=Depends(get_current_user)):
#     if user["role"] != "consultant":
#         raise HTTPException(status_code=403)
#     conn = await db.connections.find_one({"_id": PyObjectId(connection_id)})
#     if not conn or conn["consultant_id"] != str(user["_id"]):
#         raise HTTPException(status_code=404)
#     await db.connections.update_one(
#         {"_id": PyObjectId(connection_id)},
#         {"$set": {"status": "active", "started_at": datetime.utcnow()}}
#     )
#     return {"msg": "Connection accepted"}

# # ---------------- CHAT ----------------
# @app.post("/api/chat/{connection_id}")
# async def send_message(connection_id: str, message: str, user=Depends(get_current_user)):
#     conn = await db.connections.find_one({"_id": PyObjectId(connection_id), "status": "active"})
#     if not conn:
#         raise HTTPException(status_code=403)
#     if user["role"] == "patient" and conn["patient_id"] != str(user["_id"]):
#         raise HTTPException(status_code=403)
#     if user["role"] == "consultant" and conn["consultant_id"] != str(user["_id"]):
#         raise HTTPException(status_code=403)
#     chat = ChatMessage(
#         connection_id=connection_id,
#         sender_id=str(user["_id"]),
#         sender_role=user["role"],
#         message=message
#     )
#     await db.chat.insert_one(chat.dict())
#     return {"msg": "Message sent"}

# @app.get("/api/chat/{connection_id}")
# async def get_chat(connection_id: str, user=Depends(get_current_user)):
#     conn = await db.connections.find_one({"_id": PyObjectId(connection_id), "status": "active"})
#     if not conn:
#         raise HTTPException(status_code=403)
#     if user["role"] == "patient" and conn["patient_id"] != str(user["_id"]):
#         raise HTTPException(status_code=403)
#     if user["role"] == "consultant" and conn["consultant_id"] != str(user["_id"]):
#         raise HTTPException(status_code=403)
#     messages = []
#     cursor = db.chat.find({"connection_id": connection_id}).sort("timestamp", ASCENDING)
#     async for m in cursor:
#         messages.append({"sender_role": m["sender_role"], "message": m["message"], "timestamp": m["timestamp"]})
#     return messages

# # ---------------- VITALS SIMULATOR ----------------
# async def vitals_simulator():
#     while True:
#         async for patient in db.users.find({"role": "patient"}):
#             hr = random.randint(60, 100)
#             spo2 = random.randint(95, 100)
#             temp = round(random.uniform(36.5, 37.5), 1)
#             vitals = Vitals(
#                 patient_id=str(patient["_id"]),
#                 heart_rate=hr,
#                 spo2=spo2,
#                 temperature=temp
#             )
#             await db.vitals.insert_one(vitals.dict())
#         await asyncio.sleep(5)  # every 5 seconds

# @app.on_event("startup")
# async def startup_event():
#     asyncio.create_task(vitals_simulator())

# # ---------------- GET LIVE VITALS ----------------
# @app.get("/api/patient/vitals")
# async def get_vitals(user=Depends(get_current_user)):
#     if user["role"] != "patient":
#         raise HTTPException(status_code=403)
#     vitals = []
#     cursor = db.vitals.find({"patient_id": str(user["_id"])}).sort("timestamp", DESCENDING).limit(10)
#     async for v in cursor:
#         vitals.append({
#             "heart_rate": v["heart_rate"],
#             "spo2": v["spo2"],
#             "temperature": v["temperature"],
#             "timestamp": v["timestamp"]
#         })
#     return vitals
