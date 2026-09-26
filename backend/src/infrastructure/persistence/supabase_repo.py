import logging
from typing import List, Optional
from backend.src.domain.entities.room import Room, RoomStatus
from backend.src.domain.interfaces.room_repository import IRoomRepository
from backend.src.infrastructure.persistence.in_memory_repo import InMemoryRoomRepository

logger = logging.getLogger("intercom.infrastructure.supabase_repo")
TABLE = "rooms"

class SupabaseRoomRepository(IRoomRepository):
    """Supabase repository implementing IRoomRepository with resilient local fallback."""

    def __init__(self, url: Optional[str], key: Optional[str], fallback: InMemoryRoomRepository):
        self._fallback = fallback
        self._client = None

        if url and key:
            try:
                from supabase import create_client
                self._client = create_client(url, key)
                logger.info("Supabase client initialized successfully.")
            except Exception as e:
                logger.warning(f"Could not connect to Supabase: {e}. Using local in-memory store.")
                self._client = None

    async def get_all(self) -> List[Room]:
        if self._client:
            try:
                res = self._client.table(TABLE).select("*").order("name").execute()
                if res.data:
                    return [
                        Room(
                            id=str(r.get("id", "")),
                            name=r["name"],
                            label=r.get("label", r["name"].title()),
                            status=RoomStatus(r.get("status", "offline")),
                            created_at=r.get("created_at")
                        )
                        for r in res.data
                    ]
            except Exception as e:
                logger.warning(f"Supabase query failed ({e}); falling back to in-memory store.")

        return await self._fallback.get_all()

    async def get_by_name(self, room_name: str) -> Optional[Room]:
        if self._client:
            try:
                res = self._client.table(TABLE).select("*").eq("name", room_name).execute()
                if res.data:
                    r = res.data[0]
                    return Room(
                        id=str(r.get("id", "")),
                        name=r["name"],
                        label=r.get("label", r["name"].title()),
                        status=RoomStatus(r.get("status", "offline")),
                        created_at=r.get("created_at")
                    )
            except Exception as e:
                logger.warning(f"Supabase get_by_name error: {e}")

        return await self._fallback.get_by_name(room_name)

    async def create(self, room: Room) -> Room:
        if self._client:
            try:
                res = self._client.table(TABLE).insert({
                    "name": room.name,
                    "label": room.label,
                    "status": room.status.value
                }).execute()
                if res.data:
                    r = res.data[0]
                    room.id = str(r.get("id", ""))
            except Exception as e:
                logger.warning(f"Supabase create error: {e}")

        return await self._fallback.create(room)

    async def delete(self, room_name: str) -> bool:
        if self._client:
            try:
                self._client.table(TABLE).delete().eq("name", room_name).execute()
            except Exception as e:
                logger.warning(f"Supabase delete error: {e}")

        return await self._fallback.delete(room_name)

    async def update_status(self, room_name: str, status: RoomStatus) -> Optional[Room]:
        if self._client:
            try:
                self._client.table(TABLE).update({"status": status.value}).eq("name", room_name).execute()
            except Exception as e:
                logger.warning(f"Supabase update_status error: {e}")

        return await self._fallback.update_status(room_name, status)

    async def seed_default_rooms(self, count: int = 34) -> List[Room]:
        fallback_rooms = await self._fallback.seed_default_rooms(count)
        if self._client:
            try:
                existing_res = self._client.table(TABLE).select("name").execute()
                existing_names = {r["name"] for r in (existing_res.data or [])}
                to_insert = [
                    {"name": r.name, "label": r.label, "status": r.status.value}
                    for r in fallback_rooms
                    if r.name not in existing_names
                ]
                if to_insert:
                    self._client.table(TABLE).insert(to_insert).execute()
            except Exception as e:
                logger.warning(f"Supabase seed error: {e}")

        return await self.get_all()
