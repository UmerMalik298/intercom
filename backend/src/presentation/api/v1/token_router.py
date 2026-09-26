from fastapi import APIRouter, Depends, HTTPException
from backend.src.application.services.intercom_service import IntercomCallService
from backend.src.presentation.api.dependencies import get_intercom_service
from backend.src.application.dtos.token_dtos import TokenRequestDTO, TokenResponseDTO

router = APIRouter(prefix="/token", tags=["Token"])

@router.post("", response_model=TokenResponseDTO)
async def get_token(
    request: TokenRequestDTO,
    intercom_service: IntercomCallService = Depends(get_intercom_service)
):
    """
    Issues cryptographic JWT token and STUN/TURN ICE configuration
    for WebRTC connection (DTLS-SRTP encrypted).
    """
    if not request.room_name or not request.participant_name:
        raise HTTPException(status_code=400, detail="room_name and participant_name required")
    return intercom_service.issue_token(request)
