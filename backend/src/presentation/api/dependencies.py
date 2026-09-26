from functools import lru_cache
from fastapi import Depends
from backend.src.infrastructure.config.settings import settings
from backend.src.domain.interfaces.room_repository import IRoomRepository
from backend.src.domain.interfaces.media_gateway import IMediaServerGateway
from backend.src.infrastructure.persistence.in_memory_repo import InMemoryRoomRepository
from backend.src.infrastructure.persistence.supabase_repo import SupabaseRoomRepository
from backend.src.infrastructure.livekit.livekit_gateway import LiveKitMediaGateway
from backend.src.application.services.room_service import RoomApplicationService
from backend.src.application.services.intercom_service import IntercomCallService

# Singleton instances for repository and gateway (IoC Container)
_in_memory_repo = InMemoryRoomRepository(pre_seed=True, total_rooms=settings.TOTAL_ROOMS)
_room_repository = SupabaseRoomRepository(
    url=settings.SUPABASE_URL,
    key=settings.SUPABASE_SERVICE_KEY,
    fallback=_in_memory_repo
)
_media_gateway = LiveKitMediaGateway(
    url=settings.LIVEKIT_URL,
    api_key=settings.LIVEKIT_API_KEY,
    api_secret=settings.LIVEKIT_API_SECRET
)

def get_room_repository() -> IRoomRepository:
    """Dependency injection provider for IRoomRepository."""
    return _room_repository

def get_media_gateway() -> IMediaServerGateway:
    """Dependency injection provider for IMediaServerGateway."""
    return _media_gateway

def get_room_service(
    repo: IRoomRepository = Depends(get_room_repository),
    gateway: IMediaServerGateway = Depends(get_media_gateway)
) -> RoomApplicationService:
    """Dependency injection provider for RoomApplicationService."""
    return RoomApplicationService(room_repo=repo, media_gateway=gateway)

def get_intercom_service(
    repo: IRoomRepository = Depends(get_room_repository),
    gateway: IMediaServerGateway = Depends(get_media_gateway)
) -> IntercomCallService:
    """Dependency injection provider for IntercomCallService."""
    return IntercomCallService(
        room_repo=repo,
        media_gateway=gateway,
        livekit_url=settings.LIVEKIT_URL,
        ice_servers=settings.ice_servers
    )
