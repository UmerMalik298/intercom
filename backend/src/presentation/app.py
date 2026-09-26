import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.src.presentation.api.v1.rooms_router import router as rooms_router
from backend.src.presentation.api.v1.token_router import router as token_router
from backend.src.presentation.api.v1.health_router import router as health_router
from backend.src.presentation.api.v1.auth_router import router as auth_router
from backend.src.presentation.api.dependencies import (
    get_media_gateway,
    get_room_repository,
)
from backend.src.application.services.room_service import RoomApplicationService
from backend.src.infrastructure.config.settings import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("intercom.presentation.app")

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Initializing 34 Intercom Rooms via Clean Architecture RoomService...")
    try:
        # Lifespan hooks run outside FastAPI's request dependency resolver, so
        # construct the service from the concrete providers here.
        room_service = RoomApplicationService(
            room_repo=get_room_repository(),
            media_gateway=get_media_gateway(),
        )
        await room_service.seed_standard_rooms(settings.TOTAL_ROOMS)
        logger.info("34 Rooms initialized and verified.")
    except Exception as e:
        logger.warning(f"Startup room seed warning: {e}")
    yield

def create_app() -> FastAPI:
    """Application factory for the Intercom Backend."""
    app = FastAPI(
        title="Hospital & MRI WebRTC Intercom Backend",
        description="Clean Architecture implementation of Half-Duplex Push-to-Talk Intercom System",
        version="2.0.0",
        lifespan=lifespan
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.allowed_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Mount API routers under /api
    app.include_router(token_router, prefix="/api")
    app.include_router(rooms_router, prefix="/api")
    app.include_router(health_router, prefix="/api")
    app.include_router(auth_router, prefix="/api")

    @app.get("/")
    async def root():
        return {
            "status": "PTT Backend Running (Clean Architecture)",
            "version": "2.0.0",
            "total_rooms": settings.TOTAL_ROOMS,
            "architecture": "Clean Architecture / Onion Layered Design",
            "layers": [
                "Domain (Entities, Ports/Interfaces, Value Objects)",
                "Application (Use Cases, DTOs, Business Services)",
                "Infrastructure (LiveKit SFU, Coturn, Supabase, In-Memory)",
                "Presentation (FastAPI Dependency Injection, REST Routers)"
            ]
        }

    return app

app = create_app()
