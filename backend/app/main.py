from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import asyncio
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

# Import routes
from app.routes import auth_router, patient_router, consultant_router, admin_router, chat_router
from app.services import database as db_service
from app.simulator import VitalsSimulator
from app.db_seed import seed_database

# Global simulator task
simulator_task = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """FastAPI lifespan context manager"""
    # Startup
    await db_service.connect_to_mongo()
    
    # Seed database with dummy data
    await seed_database(db_service.db)
    
    # Start vitals simulator
    global simulator_task
    simulator_task = asyncio.create_task(VitalsSimulator.run_simulator(interval=5))
    
    print("✓ Application started successfully")
    
    yield
    
    # Shutdown
    if simulator_task:
        simulator_task.cancel()
        try:
            await simulator_task
        except asyncio.CancelledError:
            pass
    
    await db_service.close_mongo_connection()
    print("✓ Application shutdown complete")


# Create FastAPI app
app = FastAPI(
    title="Smart Health Monitoring Platform",
    description="Software-first healthcare monitoring system with role-based access",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Change to specific origins in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth_router)
app.include_router(patient_router)
app.include_router(consultant_router)
app.include_router(admin_router)
app.include_router(chat_router)


# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "Smart Health Monitoring Platform",
        "version": "1.0.0"
    }


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Smart Health Monitoring Platform API",
        "documentation": "/docs",
        "openapi": "/openapi.json"
    }


if __name__ == "__main__":
    import uvicorn
    
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8000"))
    
    uvicorn.run(app, host=host, port=port)
