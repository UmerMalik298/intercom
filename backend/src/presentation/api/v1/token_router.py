from fastapi import APIRouter, Depends, Header, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from backend.src.application.services.intercom_service import IntercomCallService
from backend.src.presentation.api.dependencies import get_auth_service, get_intercom_service
from backend.src.application.dtos.token_dtos import TokenRequestDTO, TokenResponseDTO
from backend.src.domain.entities.security import SecurityPrincipal, UserRole
from backend.src.infrastructure.config.settings import settings
from backend.src.infrastructure.security.supabase_auth import SupabaseAuthService

router = APIRouter(prefix="/token", tags=["Token"])
bearer = HTTPBearer(auto_error=False)

@router.post("", response_model=TokenResponseDTO)
async def get_token(
    request: TokenRequestDTO,
    intercom_service: IntercomCallService = Depends(get_intercom_service),
    auth_service: SupabaseAuthService = Depends(get_auth_service),
    credentials: HTTPAuthorizationCredentials = Depends(bearer),
    x_device_key: str | None = Header(default=None, alias="X-Device-Key"),
):
    """
    Issues cryptographic JWT token and STUN/TURN ICE configuration
    for WebRTC connection (DTLS-SRTP encrypted).
    """
    if not request.room_name or not request.participant_name:
        raise HTTPException(status_code=400, detail="room_name and participant_name required")
    principal = None
    if settings.AUTH_REQUIRED:
        try:
            if credentials:
                principal = auth_service.from_access_token(credentials.credentials)
            elif x_device_key:
                principal = auth_service.from_device_key(x_device_key, request.room_name)
            else:
                raise HTTPException(status_code=401, detail="User session or device key required")
        except HTTPException:
            raise
        except PermissionError as exc:
            raise HTTPException(status_code=403, detail=str(exc)) from exc
        except Exception as exc:
            raise HTTPException(status_code=401, detail="Invalid credentials") from exc
    else:
        role = UserRole.TECHNICIAN if request.is_technician else UserRole.PATIENT_DEVICE
        principal = SecurityPrincipal(
            subject=request.participant_name,
            role=role,
            display_name=request.participant_name,
            assigned_rooms=[request.room_name],
        )
    try:
        response = intercom_service.issue_token(
            request,
            principal=principal,
            e2ee_master_key=settings.E2EE_MASTER_KEY if settings.E2EE_ENABLED else None,
        )
        auth_service.audit(principal, "media.token_issued", request.room_name)
        return response
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
