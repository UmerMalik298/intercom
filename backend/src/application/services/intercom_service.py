import logging
import hashlib
import hmac
from typing import Dict, Any, List, Optional
from backend.src.domain.interfaces.room_repository import IRoomRepository
from backend.src.domain.interfaces.media_gateway import IMediaServerGateway
from backend.src.application.dtos.token_dtos import TokenRequestDTO, TokenResponseDTO
from backend.src.domain.entities.security import SecurityPrincipal, UserRole

logger = logging.getLogger("intercom.application.intercom_service")

class IntercomCallService:
    """Application use case service orchestrating WebRTC call sessions and priority channels."""

    def __init__(
        self,
        room_repo: IRoomRepository,
        media_gateway: IMediaServerGateway,
        livekit_url: str,
        ice_servers: Optional[List[Dict[str, Any]]] = None
    ):
        self._room_repo = room_repo
        self._media_gateway = media_gateway
        self._livekit_url = livekit_url
        self._ice_servers = ice_servers or []

    def issue_token(
        self,
        request: TokenRequestDTO,
        principal: Optional[SecurityPrincipal] = None,
        e2ee_master_key: Optional[str] = None,
    ) -> TokenResponseDTO:
        """Issues cryptographically signed token for a technician or patient endpoint."""
        if principal and not principal.can_access_room(request.room_name):
            raise PermissionError(f"Access to {request.room_name} is not assigned to this account")

        is_technician = (
            principal.role in {UserRole.ADMIN, UserRole.TECHNICIAN}
            if principal
            else request.is_technician
        )
        participant_identity = request.participant_name
        if principal:
            prefix = "technician" if is_technician else "patient-device"
            participant_identity = f"{prefix}-{principal.subject}".replace(":", "-")
        token = self._media_gateway.generate_token(
            room_name=request.room_name,
            participant_identity=participant_identity,
            is_technician=is_technician
        )
        e2ee_key = None
        if e2ee_master_key:
            e2ee_key = hmac.new(
                e2ee_master_key.encode("utf-8"),
                request.room_name.encode("utf-8"),
                hashlib.sha256,
            ).hexdigest()
        return TokenResponseDTO(
            token=token,
            livekit_url=self._livekit_url,
            ice_servers=self._ice_servers if self._ice_servers else None,
            e2ee_enabled=bool(e2ee_key),
            e2ee_key=e2ee_key,
        )

    async def broadcast_to_all_rooms(self) -> Dict[str, Any]:
        """Broadcasts global notification across all 34 rooms."""
        rooms = await self._room_repo.get_all()
        target_names = [r.name for r in rooms]

        payload = {
            "type": "broadcast",
            "message": "Global Broadcast Active from Technician Console",
            "priority": "normal"
        }
        notified = await self._media_gateway.broadcast_data(target_names, payload)

        return {
            "message": "Broadcast sent",
            "rooms_notified": notified,
            "total_rooms": len(rooms)
        }

    async def trigger_emergency_override(self) -> Dict[str, Any]:
        """Triggers hospital emergency override: cuts mics, opens speakers, sounds chime."""
        rooms = await self._room_repo.get_all()
        target_names = [r.name for r in rooms]

        payload = {
            "type": "emergency_override",
            "priority": "critical",
            "action": "mute_mic_open_speaker",
            "alert_sound": True
        }
        notified = await self._media_gateway.broadcast_data(target_names, payload)

        return {
            "message": "Emergency override broadcast sent",
            "rooms_notified": notified,
            "total_rooms": len(rooms)
        }

    async def set_remote_mute(self, room_name: Optional[str], mute_all: bool, muted: bool) -> Dict[str, Any]:
        """Sends remote mute packet to specific room or all rooms."""
        if room_name and not mute_all:
            target_names = [room_name]
        else:
            rooms = await self._room_repo.get_all()
            target_names = [r.name for r in rooms]

        payload = {
            "type": "remote_mute",
            "muted": muted,
            "target": "patient"
        }
        notified = await self._media_gateway.broadcast_data(target_names, payload)

        return {
            "message": f"Mute state set to {muted}",
            "rooms_notified": notified
        }
