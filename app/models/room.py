from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class CreateRoomBody(BaseModel):
    room_name: str
    label: Optional[str] = None

class MuteRoomBody(BaseModel):
    room_name: Optional[str] = None
    mute_all: bool = False
    muted: bool = True

class RoomSchema(BaseModel):
    id: Optional[str] = None
    name: str
    label: str
    status: str = "offline"
    created_at: Optional[datetime] = None

class RoomLiveStatus(BaseModel):
    name: str
    label: str
    online: bool
    status: str
    in_call: bool
    num_participants: int
    speaking: bool
    active_speakers: List[str] = []