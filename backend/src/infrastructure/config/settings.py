from typing import Optional, List, Dict, Any
from pydantic_settings import BaseSettings, SettingsConfigDict

class AppSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # SFU Media Server (LiveKit)
    LIVEKIT_URL: str = "ws://localhost:7880"
    LIVEKIT_PUBLIC_URL: Optional[str] = None
    LIVEKIT_API_KEY: str = "devkey"
    LIVEKIT_API_SECRET: str = "secret"

    # Persistent Storage (Supabase optional)
    SUPABASE_URL: Optional[str] = None
    SUPABASE_SERVICE_KEY: Optional[str] = None

    # Security. Keep false only for local POC development. Production must set
    # AUTH_REQUIRED=true after applying the Supabase security migration.
    AUTH_REQUIRED: bool = False
    ALLOWED_ORIGINS: str = "http://localhost:3000,http://127.0.0.1:3000"
    E2EE_ENABLED: bool = False
    E2EE_MASTER_KEY: Optional[str] = None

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

    @property
    def allowed_origins(self) -> List[str]:
        return [origin.strip() for origin in self.ALLOWED_ORIGINS.split(",") if origin.strip()]

settings = AppSettings()
