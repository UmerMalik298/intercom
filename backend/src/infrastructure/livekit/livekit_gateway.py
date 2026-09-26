import json
import logging
from typing import Dict, Any, List
from datetime import timedelta
from livekit.api import AccessToken, VideoGrants, LiveKitAPI, CreateRoomRequest, ListRoomsRequest, ListParticipantsRequest
from livekit.api.room_service import SendDataRequest
from backend.src.domain.interfaces.media_gateway import IMediaServerGateway

logger = logging.getLogger("intercom.infrastructure.livekit_gateway")

class LiveKitMediaGateway(IMediaServerGateway):
    """Adapter implementing IMediaServerGateway using LiveKit SFU server API."""

    def __init__(self, url: str, api_key: str, api_secret: str):
        self._url = url
        self._api_key = api_key
        self._api_secret = api_secret

    def generate_token(self, room_name: str, participant_identity: str, is_technician: bool = False) -> str:
        token = AccessToken(self._api_key, self._api_secret)
        grants = VideoGrants(
            room_join=True,
            room=room_name,
            can_publish=True,
            can_subscribe=True,
            can_publish_data=is_technician
        )
        token.with_ttl(timedelta(minutes=15))
        token.with_grants(grants)
        token.with_name(participant_identity)
        token.with_identity(participant_identity)
        role = "technician" if is_technician else "patient"
        token.with_metadata(f'{{"role": "{role}", "room": "{room_name}"}}')
        return token.to_jwt()

    async def create_room(self, room_name: str) -> bool:
        try:
            api = LiveKitAPI(self._url, self._api_key, self._api_secret)
            try:
                await api.room.create_room(CreateRoomRequest(name=room_name))
                return True
            finally:
                await api.aclose()
        except Exception as e:
            logger.warning(f"Could not directly create room '{room_name}' in LiveKit: {e}")
            return False

    async def get_live_presence(self) -> Dict[str, dict]:
        presence_map: Dict[str, dict] = {}
        try:
            api = LiveKitAPI(self._url, self._api_key, self._api_secret)
            try:
                rooms_resp = await api.room.list_rooms(ListRoomsRequest())
                for room in rooms_resp.rooms:
                    room_name = room.name
                    num_participants = room.num_participants

                    parts_resp = await api.room.list_participants(ListParticipantsRequest(room=room_name))
                    has_patient = any(
                        p.identity.startswith("patient") or "patient" in (p.metadata or "")
                        for p in parts_resp.participants
                    )
                    has_technician = any(
                        p.identity.startswith("technician") or "technician" in (p.metadata or "")
                        for p in parts_resp.participants
                    )
                    speaking_participants = [p.identity for p in parts_resp.participants if p.is_speaking]

                    presence_map[room_name] = {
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
            logger.debug(f"LiveKit server query not reachable ({e}); returning empty presence.")

        return presence_map

    async def broadcast_data(self, target_rooms: List[str], payload: Dict[str, Any]) -> int:
        notified = 0
        try:
            api = LiveKitAPI(self._url, self._api_key, self._api_secret)
            encoded_data = json.dumps(payload).encode()
            try:
                for room_name in target_rooms:
                    try:
                        await api.room.send_data(SendDataRequest(
                            room=room_name,
                            data=encoded_data,
                            reliable=True,
                            destination_identities=[]
                        ))
                        notified += 1
                    except Exception as err:
                        logger.debug(f"Failed to send data to room {room_name}: {err}")
            finally:
                await api.aclose()
        except Exception as ex:
            logger.error(f"LiveKit broadcast error: {ex}")

        return notified
