from dataclasses import dataclass
from enum import Enum
from typing import Optional

class ParticipantRole(str, Enum):
    TECHNICIAN = "technician"
    PATIENT = "patient"

@dataclass
class Participant:
    """Core domain entity representing an intercom participant."""
    identity: str
    room_name: str
    role: ParticipantRole
    name: Optional[str] = None
    is_speaking: bool = False
