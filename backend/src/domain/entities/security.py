from dataclasses import dataclass, field
from enum import Enum
from typing import List, Optional


class UserRole(str, Enum):
    ADMIN = "admin"
    TECHNICIAN = "technician"
    PATIENT_DEVICE = "patient_device"


@dataclass(frozen=True)
class SecurityPrincipal:
    subject: str
    role: UserRole
    display_name: str
    assigned_rooms: List[str] = field(default_factory=list)
    device_id: Optional[str] = None

    def can_access_room(self, room_name: str) -> bool:
        return self.role == UserRole.ADMIN or room_name in self.assigned_rooms

    @property
    def can_operate_console(self) -> bool:
        return self.role in {UserRole.ADMIN, UserRole.TECHNICIAN}

    @property
    def can_administer(self) -> bool:
        return self.role == UserRole.ADMIN
