from pydantic import BaseModel
from typing import Optional, List

class RoomDTO(BaseModel):
    id: Optional[str] = None
    name: str
    label: str
    status: str
    created_at: Optional[str] = None

class CreateRoomDTO(BaseModel):
    room_name: str
    label: Optional[str] = None

class MuteRequestDTO(BaseModel):
    room_name: Optional[str] = None
    mute_all: bool = False
    muted: bool = True

class RoomLiveStatusDTO(BaseModel):
    id: Optional[str] = None
    name: str
    label: str
    status: str
    online: bool
    in_call: bool
    speaking: bool
    num_participants: int
    active_speakers: List[str] = []

class RoomSummaryDTO(BaseModel):
    total: int
    online: int
    in_call: int
    offline: int

class RoomsStatusResponseDTO(BaseModel):
    rooms: List[RoomLiveStatusDTO]
    summary: RoomSummaryDTO
