from typing import Optional, List, Dict, Any
from pydantic_settings import BaseSettings, SettingsConfigDict

class AppSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # SFU Media Server (LiveKit)
    LIVEKIT_URL: str = "ws://localhost:7880"
    LIVEKIT_API_KEY: str = "devkey"
    LIVEKIT_API_SECRET: str = "secret"

    # Persistent Storage (Supabase optional)
    SUPABASE_URL: Optional[str] = None
    SUPABASE_SERVICE_KEY: Optional[str] = None

    # Hospital Topology
    TOTAL_ROOMS: int = 34
    ROOM_PREFIX: str = "room-"

    # NAT Traversal (STUN / TURN)
    STUN_SERVER: Optional[str] = None
    TURN_SERVER: Optional[str] = None
    TURN_USERNAME: Optional[str] = None
    TURN_PASSWORD: Optional[str] = None

    @property
    def ice_servers(self) -> List[Dict[str, Any]]:
        servers = []
        if self.STUN_SERVER:
            servers.append({"urls": self.STUN_SERVER})
        if self.TURN_SERVER:
            turn_entry: Dict[str, Any] = {"urls": self.TURN_SERVER}
            if self.TURN_USERNAME:
                turn_entry["username"] = self.TURN_USERNAME
            if self.TURN_PASSWORD:
                turn_entry["credential"] = self.TURN_PASSWORD
            servers.append(turn_entry)
        return servers

settings = AppSettings()
