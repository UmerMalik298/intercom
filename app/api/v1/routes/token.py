# app/api/v1/routes/token.py
from fastapi import APIRouter, HTTPException
from app.models.token import TokenRequest, TokenResponse
from app.services.livekit_service import generate_token
from app.core.config import settings

router = APIRouter()

@router.post("/token", response_model=TokenResponse)
async def get_token(request: TokenRequest):
    if not request.room_name or not request.participant_name:
        raise HTTPException(status_code=400, detail="room_name and participant_name required")
    
    token = generate_token(request.room_name, request.participant_name, request.is_technician)

    # Provide configured STUN/TURN ICE servers for NAT traversal & fallback relay
    ice_servers = []
    if settings.STUN_SERVER:
        ice_servers.append({"urls": settings.STUN_SERVER})
    if settings.TURN_SERVER:
        ice_server_entry = {"urls": settings.TURN_SERVER}
        if settings.TURN_USERNAME:
            ice_server_entry["username"] = settings.TURN_USERNAME
        if settings.TURN_PASSWORD:
            ice_server_entry["credential"] = settings.TURN_PASSWORD
        ice_servers.append(ice_server_entry)

    return TokenResponse(
        token=token,
        livekit_url=settings.LIVEKIT_URL,
        ice_servers=ice_servers if ice_servers else None
    )