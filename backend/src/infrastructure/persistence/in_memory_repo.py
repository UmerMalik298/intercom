import asyncio
from typing import List, Dict, Optional
from datetime import datetime, timezone
from backend.src.domain.entities.room import Room, RoomStatus
from backend.src.domain.interfaces.room_repository import IRoomRepository

class InMemoryRoomRepository(IRoomRepository):
    """Thread-safe in-memory repository implementing IRoomRepository."""

    def __init__(self, pre_seed: bool = True, total_rooms: int = 34):
        self._rooms: Dict[str, Room] = {}
        self._lock = asyncio.Lock()
        if pre_seed:
            self._seed_sync(total_rooms)

    def _seed_sync(self, count: int):
        now = datetime.now(timezone.utc).isoformat()
        for i in range(1, count + 1):
            name = f"room-{i}"
            label = f"Room {i:02d}"
            self._rooms[name] = Room(
                id=str(i),
                name=name,
                label=label,
                status=RoomStatus.OFFLINE,
                created_at=now
            )

    async def get_all(self) -> List[Room]:
        async with self._lock:
            # Sort by room number
            def extract_num(r: Room):
                parts = r.name.split("-")
                return int(parts[-1]) if parts[-1].isdigit() else 999
            return sorted(list(self._rooms.values()), key=extract_num)

    async def get_by_name(self, room_name: str) -> Optional[Room]:
        async with self._lock:
            return self._rooms.get(room_name)

    async def create(self, room: Room) -> Room:
        async with self._lock:
            self._rooms[room.name] = room
            return room

    async def delete(self, room_name: str) -> bool:
        async with self._lock:
            if room_name in self._rooms:
                del self._rooms[room_name]
                return True
            return False

    async def update_status(self, room_name: str, status: RoomStatus) -> Optional[Room]:
        async with self._lock:
            room = self._rooms.get(room_name)
            if room:
                room.status = status
                return room
            return None

    async def seed_default_rooms(self, count: int = 34) -> List[Room]:
        async with self._lock:
            self._seed_sync(count)
        return await self.get_all()
