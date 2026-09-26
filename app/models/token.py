from pydantic import BaseModel
from typing import Optional, List, Dict, Any

class TokenRequest(BaseModel):
    room_name: str
    participant_name: str
    is_technician: bool = False

class TokenResponse(BaseModel):
    token: str
    livekit_url: str
    ice_servers: Optional[List[Dict[str, Any]]] = None