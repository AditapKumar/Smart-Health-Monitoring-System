from .auth import router as auth_router
from .patient import router as patient_router
from .consultant import router as consultant_router
from .admin import router as admin_router
from .chat import router as chat_router

__all__ = [
    "auth_router",
    "patient_router",
    "consultant_router",
    "admin_router",
    "chat_router",
]
