from pydantic import BaseModel
from typing import Optional, List, Dict, Any

class TokenRequestDTO(BaseModel):
    room_name: str
    participant_name: str
    is_technician: bool = False

class TokenResponseDTO(BaseModel):
    token: str
    livekit_url: str
    ice_servers: Optional[List[Dict[str, Any]]] = None
    e2ee_enabled: bool = False
    e2ee_key: Optional[str] = None
