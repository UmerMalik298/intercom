from functools import lru_cache
from fastapi import Depends, Header, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from backend.src.infrastructure.config.settings import settings
from backend.src.domain.interfaces.room_repository import IRoomRepository
from backend.src.domain.interfaces.media_gateway import IMediaServerGateway
from backend.src.infrastructure.persistence.in_memory_repo import InMemoryRoomRepository
from backend.src.infrastructure.persistence.supabase_repo import SupabaseRoomRepository
from backend.src.infrastructure.livekit.livekit_gateway import LiveKitMediaGateway
from backend.src.application.services.room_service import RoomApplicationService
from backend.src.application.services.intercom_service import IntercomCallService
from backend.src.domain.entities.security import SecurityPrincipal, UserRole
from backend.src.infrastructure.security.supabase_auth import SupabaseAuthService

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
_auth_service = SupabaseAuthService(settings.SUPABASE_URL, settings.SUPABASE_SERVICE_KEY)
_bearer = HTTPBearer(auto_error=False)

def get_room_repository() -> IRoomRepository:
    """Dependency injection provider for IRoomRepository."""
    return _room_repository

def get_media_gateway() -> IMediaServerGateway:
    """Dependency injection provider for IMediaServerGateway."""
    return _media_gateway

def get_auth_service() -> SupabaseAuthService:
    return _auth_service

def get_current_principal(
    credentials: HTTPAuthorizationCredentials = Depends(_bearer),
) -> SecurityPrincipal:
    if not settings.AUTH_REQUIRED:
        return SecurityPrincipal(
            subject="development-technician",
            role=UserRole.ADMIN,
            display_name="Development Administrator",
            assigned_rooms=[],
        )
    if not credentials or credentials.scheme.lower() != "bearer":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication required")
    try:
        return _auth_service.from_access_token(credentials.credentials)
    except PermissionError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired session") from exc

def require_console_user(
    principal: SecurityPrincipal = Depends(get_current_principal),
) -> SecurityPrincipal:
    if not principal.can_operate_console:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Technician role required")
    return principal

def require_admin(
    principal: SecurityPrincipal = Depends(get_current_principal),
) -> SecurityPrincipal:
    if not principal.can_administer:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Administrator role required")
    return principal

def get_token_principal(
    room_name: str,
    credentials: HTTPAuthorizationCredentials = Depends(_bearer),
    x_device_key: str | None = Header(default=None, alias="X-Device-Key"),
) -> SecurityPrincipal:
    if not settings.AUTH_REQUIRED:
        return SecurityPrincipal(
            subject="development-client",
            role=UserRole.ADMIN,
            display_name="Development Client",
            assigned_rooms=[],
        )
    try:
        if credentials:
            return _auth_service.from_access_token(credentials.credentials)
        if x_device_key:
            return _auth_service.from_device_key(x_device_key, room_name)
    except PermissionError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials") from exc
    raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User session or device key required")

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
        livekit_url=settings.LIVEKIT_PUBLIC_URL or settings.LIVEKIT_URL,
        ice_servers=settings.ice_servers
    )
