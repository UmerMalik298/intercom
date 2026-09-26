from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Optional

class RoomStatus(str, Enum):
    OFFLINE = "offline"
    ONLINE = "online"
    IN_CALL = "in-call"
    SPEAKING = "speaking"

@dataclass
class Room:
    """Core domain entity representing an isolation / MRI intercom room."""
    name: str
    label: str
    id: Optional[str] = None
    status: RoomStatus = RoomStatus.OFFLINE
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def mark_online(self):
        self.status = RoomStatus.ONLINE

    def mark_offline(self):
        self.status = RoomStatus.OFFLINE

    def mark_in_call(self):
        self.status = RoomStatus.IN_CALL

    def mark_speaking(self):
        self.status = RoomStatus.SPEAKING
