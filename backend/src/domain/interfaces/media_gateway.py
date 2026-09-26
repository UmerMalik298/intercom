from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional

class IMediaServerGateway(ABC):
    """Interface (port) for communicating with the WebRTC SFU Media Server (LiveKit)."""

    @abstractmethod
    def generate_token(self, room_name: str, participant_identity: str, is_technician: bool = False) -> str:
        """Generates a secure cryptographic JWT token for WebRTC connection."""
        pass

    @abstractmethod
    async def create_room(self, room_name: str) -> bool:
        """Creates room in the media server."""
        pass

    @abstractmethod
    async def get_live_presence(self) -> Dict[str, dict]:
        """Queries the media server to discover active participants, callers, and speaking states."""
        pass

    @abstractmethod
    async def broadcast_data(self, target_rooms: List[str], payload: Dict[str, Any]) -> int:
        """Sends data channel message across multiple rooms (broadcast / priority)."""
        pass
