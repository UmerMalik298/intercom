from abc import ABC, abstractmethod
from typing import List, Optional
from backend.src.domain.entities.room import Room, RoomStatus

class IRoomRepository(ABC):
    """Interface (port) for persisting and retrieving intercom rooms."""

    @abstractmethod
    async def get_all(self) -> List[Room]:
        """Retrieves all rooms sorted by room number."""
        pass

    @abstractmethod
    async def get_by_name(self, room_name: str) -> Optional[Room]:
        """Finds a room by unique room_name."""
        pass

    @abstractmethod
    async def create(self, room: Room) -> Room:
        """Stores a new room entity."""
        pass

    @abstractmethod
    async def delete(self, room_name: str) -> bool:
        """Deletes a room by room_name."""
        pass

    @abstractmethod
    async def update_status(self, room_name: str, status: RoomStatus) -> Optional[Room]:
        """Updates the status of a room."""
        pass

    @abstractmethod
    async def seed_default_rooms(self, count: int = 34) -> List[Room]:
        """Ensures all standard isolation rooms (1 to count) exist."""
        pass
