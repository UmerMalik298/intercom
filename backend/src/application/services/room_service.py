import logging
from typing import List
from backend.src.domain.entities.room import Room, RoomStatus
from backend.src.domain.interfaces.room_repository import IRoomRepository
from backend.src.domain.interfaces.media_gateway import IMediaServerGateway
from backend.src.domain.exceptions.domain_exceptions import RoomAlreadyExistsException, RoomNotFoundException
from backend.src.application.dtos.room_dtos import (
    RoomDTO, RoomLiveStatusDTO, RoomsStatusResponseDTO, RoomSummaryDTO
)

logger = logging.getLogger("intercom.application.room_service")

class RoomApplicationService:
    """Application use case service orchestrating intercom room operations."""

    def __init__(self, room_repo: IRoomRepository, media_gateway: IMediaServerGateway):
        self._room_repo = room_repo
        self._media_gateway = media_gateway

    async def list_rooms(self) -> List[RoomDTO]:
        """Returns all 34 rooms as DTOs."""
        rooms = await self._room_repo.get_all()
        return [
            RoomDTO(
                id=r.id,
                name=r.name,
                label=r.label,
                status=r.status.value,
                created_at=r.created_at
            )
            for r in rooms
        ]

    async def get_realtime_status(self) -> RoomsStatusResponseDTO:
        """
        Combines persistent room records with real-time SFU media presence
        to deliver exact Online/Offline, In-Call, and Active Speaker states.
        """
        rooms = await self._room_repo.get_all()
        live_presence = await self._media_gateway.get_live_presence()

        detailed_rooms: List[RoomLiveStatusDTO] = []
        total_online = 0
        total_in_call = 0

        for r in rooms:
            presence = live_presence.get(r.name, {})
            is_online = presence.get("online", False) or r.status == RoomStatus.ONLINE
            is_in_call = presence.get("in_call", False)
            is_speaking = presence.get("speaking", False)
            num_participants = presence.get("num_participants", 0)

            if is_online:
                total_online += 1
            if is_in_call:
                total_in_call += 1

            status_str = "in-call" if is_in_call else ("online" if is_online else "offline")

            detailed_rooms.append(
                RoomLiveStatusDTO(
                    id=r.id,
                    name=r.name,
                    label=r.label,
                    status=status_str,
                    online=is_online,
                    in_call=is_in_call,
                    speaking=is_speaking,
                    num_participants=num_participants,
                    active_speakers=presence.get("active_speakers", [])
                )
            )

        summary = RoomSummaryDTO(
            total=len(detailed_rooms),
            online=total_online,
            in_call=total_in_call,
            offline=len(detailed_rooms) - total_online
        )

        return RoomsStatusResponseDTO(rooms=detailed_rooms, summary=summary)

    async def seed_standard_rooms(self, count: int = 34) -> List[RoomDTO]:
        """Ensures all standard 34 rooms exist in repository."""
        rooms = await self._room_repo.seed_default_rooms(count)
        return [
            RoomDTO(
                id=r.id,
                name=r.name,
                label=r.label,
                status=r.status.value,
                created_at=r.created_at
            )
            for r in rooms
        ]

    async def create_room(self, room_name: str, label: str) -> RoomDTO:
        existing = await self._room_repo.get_by_name(room_name)
        if existing:
            raise RoomAlreadyExistsException(room_name)

        new_room = Room(name=room_name, label=label)
        created = await self._room_repo.create(new_room)
        await self._media_gateway.create_room(room_name)

        return RoomDTO(
            id=created.id,
            name=created.name,
            label=created.label,
            status=created.status.value,
            created_at=created.created_at
        )

    async def delete_room(self, room_name: str) -> bool:
        existing = await self._room_repo.get_by_name(room_name)
        if not existing:
            raise RoomNotFoundException(room_name)
        return await self._room_repo.delete(room_name)
