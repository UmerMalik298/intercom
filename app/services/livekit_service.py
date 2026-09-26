# app/services/livekit_service.py
import logging
from typing import Dict, List, Optional
from datetime import timedelta
from livekit.api import AccessToken, VideoGrants, LiveKitAPI, ListRoomsRequest, ListParticipantsRequest
from app.core.config import settings

logger = logging.getLogger(__name__)

def generate_token(room_name: str, participant_name: str, is_technician: bool = False) -> str:
    """
    Generates a cryptographically signed JWT token for LiveKit WebRTC session.
    DTLS-SRTP media encryption is automatically negotiated by LiveKit using this token.
    """
    token = AccessToken(settings.LIVEKIT_API_KEY, settings.LIVEKIT_API_SECRET)
    
    grants = VideoGrants(
        room_join=True,
        room=room_name,
        can_publish=True,
        can_subscribe=True,
        can_publish_data=True
    )
    
    # 24-hour token validity for continuous intercom operation
    token.with_ttl(timedelta(hours=24))
    token.with_grants(grants)
    token.with_name(participant_name)
    token.with_identity(participant_name)
    token.with_metadata(f'{{"role": "{"technician" if is_technician else "patient"}", "room": "{room_name}"}}')
    
    return token.to_jwt()

async def get_live_rooms_status() -> Dict[str, dict]:
    """
    Queries LiveKit server to get live presence status for rooms:
    - num_participants
    - has_patient (is patient online)
    - has_technician (is technician connected)
    - active_speaker / speaking identities
    """
    status_map = {}
    try:
        api = LiveKitAPI(
            settings.LIVEKIT_URL,
            settings.LIVEKIT_API_KEY,
            settings.LIVEKIT_API_SECRET
        )
        try:
            rooms_resp = await api.room.list_rooms(ListRoomsRequest())
            for room in rooms_resp.rooms:
                room_name = room.name
                num_participants = room.num_participants
                
                # Fetch participants for this active room
                part_resp = await api.room.list_participants(ListParticipantsRequest(room=room_name))
                has_patient = any(p.identity.startswith("patient") or "patient" in (p.metadata or "") for p in part_resp.participants)
                has_technician = any(p.identity.startswith("technician") or "technician" in (p.metadata or "") for p in part_resp.participants)
                speaking_participants = [p.identity for p in part_resp.participants if p.is_speaking]

                status_map[room_name] = {
                    "online": has_patient,
                    "in_call": has_technician and has_patient,
                    "has_technician": has_technician,
                    "num_participants": num_participants,
                    "speaking": len(speaking_participants) > 0,
                    "active_speakers": speaking_participants,
                }
        finally:
            await api.aclose()
    except Exception as e:
        logger.debug(f"LiveKit server query offline/unavailable ({e}); returning fallback status.")
    
    return status_map