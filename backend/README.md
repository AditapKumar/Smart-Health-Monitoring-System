# Smart Health Monitoring Platform - Backend

A production-ready FastAPI backend for a comprehensive smart health monitoring system with role-based access control, real-time vitals simulation, and secure patient-consultant connections.

##  Architecture

### Technology Stack
- **Framework**: FastAPI
- **Database**: MongoDB (with optimized indexes for time-series data)
- **Authentication**: JWT-based with bcrypt password hashing
- **Async Driver**: Motor (MongoDB async client)
- **Validation**: Pydantic v2

### Folder Structure
```
backend/
├── app/
│   ├── main.py                 # Application entry point
│   ├── __init__.py
│   ├── core/                   # Authentication & security
│   │   ├── security.py         # JWT and password utilities
│   │   └── dependencies.py     # FastAPI dependencies
│   ├── models/                 # Database models
│   │   ├── user.py
│   │   ├── vitals.py
│   │   ├── connection.py
│   │   ├── chat.py
│   │   └── __init__.py
│   ├── schemas/                # Pydantic request/response schemas
│   │   ├── user.py
│   │   ├── vitals.py
│   │   ├── connection.py
│   │   ├── chat.py
│   │   └── __init__.py
│   ├── routes/                 # API endpoints
│   │   ├── auth.py             # /api/auth
│   │   ├── patient.py          # /api/patient
│   │   ├── consultant.py       # /api/consultant
│   │   ├── admin.py            # /api/admin
│   │   ├── chat.py             # /api/chat
│   │   └── __init__.py
│   ├── services/               # Business logic
│   │   ├── database.py         # MongoDB operations
│   │   └── __init__.py
│   ├── simulator/              # Vitals generation engine
│   │   └── __init__.py
│   └── utils/                  # Helper functions
│       └── __init__.py
├── requirements.txt
├── .env
└── README.md
```

##  Getting Started

### Prerequisites
- Python 3.8+
- MongoDB connection string

### Installation

1. **Install dependencies**:
```bash
pip install -r requirements.txt
```

2. **Configure environment** (`.env`):
```env
MONGO_URI=mongodb+srv://your_user:your_password@cluster.mongodb.net/?appName=Cluster0
DB_NAME=smart_health
SECRET_KEY=your-secret-key-change-in-production
ACCESS_TOKEN_EXPIRE_MINUTES=60
HOST=0.0.0.0
PORT=8000
```

3. **Run the server**:
```bash
python -m uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

##  API Documentation

### Interactive API Docs
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

### Authentication
All endpoints (except `/api/auth/*`) require JWT token in the `Authorization` header:
```
Authorization: Bearer <your-token>
```

##  User Roles & Permissions

### Patient
- View and update own health profile
- Connect with consultants
- Access live vitals data
- Chat with connected consultant
- View connection history

### Consultant
- View connected patients' profiles
- Access patients' vitals and medical history
- Accept/reject connection requests
- Chat with connected patients
- Manage own professional profile

### Admin
- View all users (grouped by role)
- Promote/demote users
- View system statistics
- Monitor active connections

##  API Endpoints

### Authentication
- `POST /api/auth/signup` - Register new user
- `POST /api/auth/login` - Login and get JWT token

### Patient
- `GET /api/patient/me` - Get patient profile
- `PUT /api/patient/me` - Update patient profile
- `GET /api/patient/vitals` - Get vitals history
- `GET /api/patient/available-consultants` - List consultants
- `POST /api/patient/request-connection/{consultant_id}` - Request connection
- `GET /api/patient/connections` - Get all connections
- `GET /api/patient/active-connection` - Get active connection

### Consultant
- `GET /api/consultant/me` - Get consultant profile
- `PUT /api/consultant/me` - Update consultant profile
- `GET /api/consultant/pending-requests` - Get pending requests
- `POST /api/consultant/accept-connection/{connection_id}` - Accept request
- `POST /api/consultant/reject-connection/{connection_id}` - Reject request
- `GET /api/consultant/connections` - Get all connections
- `GET /api/consultant/patient/{connection_id}/profile` - Get patient profile
- `GET /api/consultant/patient/{connection_id}/vitals` - Get patient vitals
- `POST /api/consultant/terminate-connection/{connection_id}` - End connection

### Admin
- `GET /api/admin/users` - Get all users by role
- `GET /api/admin/users/by-role/{role}` - Get users by specific role
- `POST /api/admin/promote-consultant/{user_id}` - Promote to consultant
- `POST /api/admin/promote-admin/{user_id}` - Promote to admin
- `POST /api/admin/demote-patient/{user_id}` - Demote to patient
- `GET /api/admin/system-stats` - Get system statistics

### Chat
- `POST /api/chat/{connection_id}/send` - Send message
- `GET /api/chat/{connection_id}/messages` - Get conversation history

## 💉 Vitals Simulator

The backend includes a built-in vitals simulator that:
- Generates realistic medical data for all patients
- Runs concurrently with the API server
- Supports two profiles:
  - **Normal**: Heart rate 60-100 bpm, SpO₂ 95-100%, Temp 36.5-37.5°C
  - **Elevated**: Heart rate 90-120 bpm, SpO₂ 92-98%, Temp 37.5-38.5°C
- Creates records every 5 seconds per patient

The simulator is fully replaceable with real sensor integration.

##  Database Schema

### Users Collection
```json
{
  "_id": ObjectId,
  "username": "user_1234567_abc123",
  "email": "user@example.com",
  "password_hash": "bcrypt_hash",
  "role": "patient|consultant|admin",
  "height": 175.0,
  "weight": 70.0,
  "BMI": 22.86,
  "medical_history": ["Diabetes", "Hypertension"],
  "medicines": ["Metformin", "Lisinopril"],
  "allergies": ["Penicillin"],
  "pre_existing_conditions": ["Type 2 Diabetes"],
  "about": "Board certified cardiologist",
  "qualifications": "MD, FACC",
  "medical_expertise": "Cardiology",
  "created_at": ISODate,
  "updated_at": ISODate
}
```

### Vitals Collection (Time-Series)
```json
{
  "_id": ObjectId,
  "patient_id": ObjectId,
  "heart_rate": 75,
  "spo2": 98,
  "temperature": 37.2,
  "timestamp": ISODate
}
```

### Connections Collection
```json
{
  "_id": ObjectId,
  "patient_id": ObjectId,
  "consultant_id": ObjectId,
  "status": "requested|active|terminated",
  "started_at": ISODate,
  "ended_at": ISODate,
  "created_at": ISODate
}
```

### Chat Collection
```json
{
  "_id": ObjectId,
  "connection_id": ObjectId,
  "sender_id": ObjectId,
  "sender_role": "patient|consultant",
  "message": "text",
  "timestamp": ISODate
}
```

##  Key Features

 **Secure Authentication**
- JWT-based token authentication
- Bcrypt password hashing
- Role-based access control at API level

 **Realistic Vitals Simulation**
- Two randomized profiles (normal, elevated)
- Continuous generation per patient
- Timestamp-based records

 **Patient-Consultant Connections**
- One patient → one active consultant
- One consultant → many patients
- Automatic termination of previous connections
- Access revoked after termination

 **Persistent Chat System**
- Connection-based messaging
- Role identification
- Access restricted to active connections

 **Production-Ready**
- Async/await throughout
- Optimized MongoDB indexes
- Error handling & validation
- CORS support
- Health check endpoint

##  System Behavior

### Connection Lifecycle
1. **Requested**: Patient requests connection with consultant
2. **Active**: Consultant accepts request
   - Consultant gains access to patient data
   - Chat becomes available
3. **Terminated**: Either party can end connection
   - All access is immediately revoked
   - Previous data is no longer accessible

### Vitals Generation
- Each patient receives vitals every 5 seconds
- Records include: Heart Rate, SpO₂, Temperature, Timestamp
- Data stored in MongoDB for historical analysis
- Available via API with customizable limits

##  Development

### Run in development mode:
```bash
python -m uvicorn app.main:app --reload
```

### Run with custom settings:
```bash
HOST=localhost PORT=8001 python -m uvicorn app.main:app
```

##  Notes

- Username is auto-generated (format: `user_<timestamp>_<random>`)
- All times are stored in UTC
- BMI is calculated automatically on profile update
- Default token expiration: 60 minutes
- Change `SECRET_KEY` in production!

##  Future Enhancements

- WebSocket support for real-time updates
- RAG-based AI medical assistant
- Real IoT sensor integration
- Advanced vitals analytics
- Notification system
- Audit logging

