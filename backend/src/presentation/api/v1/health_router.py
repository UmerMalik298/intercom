from fastapi import APIRouter
from backend.src.infrastructure.config.settings import settings

router = APIRouter(tags=["Health"])

@router.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "PTT Intercom Clean Architecture Backend",
        "total_rooms": settings.TOTAL_ROOMS,
        "media_server": settings.LIVEKIT_URL,
        "auth_required": settings.AUTH_REQUIRED,
        "e2ee_enabled": settings.E2EE_ENABLED,
    }
