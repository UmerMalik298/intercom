import hashlib
import logging
from typing import Optional

from backend.src.domain.entities.security import SecurityPrincipal, UserRole

logger = logging.getLogger("intercom.infrastructure.supabase_auth")


class SupabaseAuthService:
    """Validates Supabase sessions and registered patient device credentials."""

    def __init__(self, url: Optional[str], service_key: Optional[str]):
        self._client = None
        self._auth_client = None
        if url and service_key:
            try:
                from supabase import create_client
                self._client = create_client(url, service_key)
                # Keep authentication session state isolated from the service-role
                # PostgREST client, which must retain its RLS-bypass credential.
                self._auth_client = create_client(url, service_key)
            except Exception as exc:
                logger.warning("Supabase auth initialization failed: %s", exc)

    @property
    def configured(self) -> bool:
        return self._client is not None

    def sign_in(self, email: str, password: str) -> dict:
        if not self._client:
            raise RuntimeError("Supabase authentication is not configured")
        response = self._auth_client.auth.sign_in_with_password({"email": email, "password": password})
        if not response.session or not response.user:
            raise ValueError("Invalid email or password")
        principal = self._principal_for_user(str(response.user.id), response.user.email or email)
        return {
            "access_token": response.session.access_token,
            "refresh_token": response.session.refresh_token,
            "expires_in": response.session.expires_in,
            "user": self.serialize(principal),
        }

    def from_access_token(self, access_token: str) -> SecurityPrincipal:
        if not self._client:
            raise RuntimeError("Supabase authentication is not configured")
        response = self._auth_client.auth.get_user(access_token)
        if not response.user:
            raise ValueError("Invalid or expired access token")
        return self._principal_for_user(
            str(response.user.id), response.user.email or str(response.user.id)
        )

    def from_device_key(self, device_key: str, room_name: str) -> SecurityPrincipal:
        if not self._client:
            raise RuntimeError("Supabase authentication is not configured")
        key_hash = hashlib.sha256(device_key.encode("utf-8")).hexdigest()
        response = (
            self._client.table("intercom_devices")
            .select("id,name,room_name,enabled")
            .eq("api_key_hash", key_hash)
            .eq("room_name", room_name)
            .eq("enabled", True)
            .limit(1)
            .execute()
        )
        if not response.data:
            raise ValueError("Invalid device credential for this room")
        device = response.data[0]
        return SecurityPrincipal(
            subject=f"device:{device['id']}",
            role=UserRole.PATIENT_DEVICE,
            display_name=device.get("name") or f"Patient {room_name}",
            assigned_rooms=[room_name],
            device_id=str(device["id"]),
        )

    def _principal_for_user(self, user_id: str, fallback_name: str) -> SecurityPrincipal:
        profile_response = (
            self._client.table("intercom_profiles")
            .select("display_name,role,enabled")
            .eq("user_id", user_id)
            .limit(1)
            .execute()
        )
        if not profile_response.data or not profile_response.data[0].get("enabled", False):
            raise PermissionError("This account is not enabled for the intercom")
        profile = profile_response.data[0]
        role = UserRole(profile["role"])
        assigned_rooms = []
        if role != UserRole.ADMIN:
            assignments = (
                self._client.table("intercom_room_assignments")
                .select("room_name")
                .eq("user_id", user_id)
                .execute()
            )
            assigned_rooms = [item["room_name"] for item in (assignments.data or [])]
        return SecurityPrincipal(
            subject=user_id,
            role=role,
            display_name=profile.get("display_name") or fallback_name,
            assigned_rooms=assigned_rooms,
        )

    def audit(self, principal: SecurityPrincipal, action: str, room_name: Optional[str] = None, details: Optional[dict] = None) -> None:
        if not self._client:
            return
        try:
            self._client.table("intercom_audit_log").insert({
                "actor_id": principal.subject,
                "actor_role": principal.role.value,
                "action": action,
                "room_name": room_name,
                "details": details or {},
            }).execute()
        except Exception as exc:
            logger.warning("Could not write audit event %s: %s", action, exc)

    @staticmethod
    def serialize(principal: SecurityPrincipal) -> dict:
        return {
            "id": principal.subject,
            "display_name": principal.display_name,
            "role": principal.role.value,
            "assigned_rooms": principal.assigned_rooms,
        }
