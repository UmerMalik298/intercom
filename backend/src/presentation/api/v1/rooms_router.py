from typing import List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException
from backend.src.application.services.room_service import RoomApplicationService
from backend.src.application.services.intercom_service import IntercomCallService
from backend.src.presentation.api.dependencies import get_room_service, get_intercom_service
from backend.src.application.dtos.room_dtos import (
    RoomDTO, RoomsStatusResponseDTO, CreateRoomDTO, MuteRequestDTO
)
from backend.src.domain.exceptions.domain_exceptions import (
    RoomAlreadyExistsException, RoomNotFoundException
)

router = APIRouter(prefix="/rooms", tags=["Rooms"])

@router.get("", response_model=Dict[str, Any])
async def list_rooms(
    room_service: RoomApplicationService = Depends(get_room_service)
):
    """Lists all 34 rooms."""
    rooms = await room_service.list_rooms()
    return {"rooms": [r.model_dump() for r in rooms], "total": len(rooms)}

@router.get("/status", response_model=RoomsStatusResponseDTO)
async def get_rooms_status(
    room_service: RoomApplicationService = Depends(get_room_service)
):
    """
    Returns real-time Online/Offline indicators, active calls,
    and speaking states across all 34 rooms.
    """
    return await room_service.get_realtime_status()

@router.post("/seed", response_model=Dict[str, Any])
async def seed_rooms(
    room_service: RoomApplicationService = Depends(get_room_service)
):
    """Forces seeding of the 34 isolation/MRI rooms."""
    rooms = await room_service.seed_standard_rooms(34)
    return {
        "message": "Seeded 34 intercom rooms successfully",
        "count": len(rooms),
        "rooms": [r.model_dump() for r in rooms]
    }

@router.post("/create", response_model=Dict[str, Any])
async def create_room(
    body: CreateRoomDTO,
    room_service: RoomApplicationService = Depends(get_room_service)
):
    try:
        label = body.label or body.room_name.replace("-", " ").title()
        room = await room_service.create_room(body.room_name, label)
        return {"message": f"Room {body.room_name} created", "room": room.model_dump()}
    except RoomAlreadyExistsException as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.delete("/{room_name}", response_model=Dict[str, Any])
async def delete_room(
    room_name: str,
    room_service: RoomApplicationService = Depends(get_room_service)
):
    try:
        await room_service.delete_room(room_name)
        return {"message": f"Room {room_name} deleted"}
    except RoomNotFoundException as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.post("/broadcast", response_model=Dict[str, Any])
async def broadcast_to_all(
    intercom_service: IntercomCallService = Depends(get_intercom_service)
):
    """Broadcasts notification packet to all 34 rooms."""
    return await intercom_service.broadcast_to_all_rooms()

@router.post("/emergency-override", response_model=Dict[str, Any])
async def emergency_override(
    intercom_service: IntercomCallService = Depends(get_intercom_service)
):
    """Triggers hospital emergency override across all 34 rooms."""
    return await intercom_service.trigger_emergency_override()

@router.post("/mute", response_model=Dict[str, Any])
async def mute_rooms(
    body: MuteRequestDTO,
    intercom_service: IntercomCallService = Depends(get_intercom_service)
):
    """Sends remote mute packet to target room or all rooms."""
    return await intercom_service.set_remote_mute(
        room_name=body.room_name,
        mute_all=body.mute_all,
        muted=body.muted
    )
