from typing import List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException
from backend.src.application.services.room_service import RoomApplicationService
from backend.src.application.services.intercom_service import IntercomCallService
from backend.src.presentation.api.dependencies import (
    get_room_service,
    get_intercom_service,
    require_admin,
    require_console_user,
)
from backend.src.domain.entities.security import SecurityPrincipal, UserRole
from backend.src.application.dtos.room_dtos import (
    RoomDTO, RoomsStatusResponseDTO, CreateRoomDTO, MuteRequestDTO
)
from backend.src.domain.exceptions.domain_exceptions import (
    RoomAlreadyExistsException, RoomNotFoundException
)

router = APIRouter(prefix="/rooms", tags=["Rooms"])

@router.get("", response_model=Dict[str, Any])
async def list_rooms(
    room_service: RoomApplicationService = Depends(get_room_service),
    principal: SecurityPrincipal = Depends(require_console_user),
):
    """Lists all 34 rooms."""
    rooms = await room_service.list_rooms()
    if principal.role != UserRole.ADMIN:
        rooms = [room for room in rooms if room.name in principal.assigned_rooms]
    return {"rooms": [r.model_dump() for r in rooms], "total": len(rooms)}

@router.get("/status", response_model=RoomsStatusResponseDTO)
async def get_rooms_status(
    room_service: RoomApplicationService = Depends(get_room_service),
    principal: SecurityPrincipal = Depends(require_console_user),
):
    """
    Returns real-time Online/Offline indicators, active calls,
    and speaking states across all 34 rooms.
    """
    response = await room_service.get_realtime_status()
    if principal.role == UserRole.ADMIN:
        return response
    visible = [room for room in response.rooms if room.name in principal.assigned_rooms]
    response.rooms = visible
    response.summary.total = len(visible)
    response.summary.online = sum(1 for room in visible if room.online)
    response.summary.in_call = sum(1 for room in visible if room.in_call)
    response.summary.offline = sum(1 for room in visible if not room.online)
    return response

@router.post("/seed", response_model=Dict[str, Any])
async def seed_rooms(
    room_service: RoomApplicationService = Depends(get_room_service),
    _principal: SecurityPrincipal = Depends(require_admin),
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
    room_service: RoomApplicationService = Depends(get_room_service),
    _principal: SecurityPrincipal = Depends(require_admin),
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
    room_service: RoomApplicationService = Depends(get_room_service),
    _principal: SecurityPrincipal = Depends(require_admin),
):
    try:
        await room_service.delete_room(room_name)
        return {"message": f"Room {room_name} deleted"}
    except RoomNotFoundException as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.post("/broadcast", response_model=Dict[str, Any])
async def broadcast_to_all(
    intercom_service: IntercomCallService = Depends(get_intercom_service),
    _principal: SecurityPrincipal = Depends(require_console_user),
):
    """Broadcasts notification packet to all 34 rooms."""
    return await intercom_service.broadcast_to_all_rooms()

@router.post("/emergency-override", response_model=Dict[str, Any])
async def emergency_override(
    intercom_service: IntercomCallService = Depends(get_intercom_service),
    _principal: SecurityPrincipal = Depends(require_console_user),
):
    """Triggers hospital emergency override across all 34 rooms."""
    return await intercom_service.trigger_emergency_override()

@router.post("/mute", response_model=Dict[str, Any])
async def mute_rooms(
    body: MuteRequestDTO,
    intercom_service: IntercomCallService = Depends(get_intercom_service),
    principal: SecurityPrincipal = Depends(require_console_user),
):
    """Sends remote mute packet to target room or all rooms."""
    if body.room_name and not principal.can_access_room(body.room_name):
        raise HTTPException(status_code=403, detail=f"Access to {body.room_name} is not assigned")
    if body.mute_all and principal.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Only administrators can mute all rooms")
    return await intercom_service.set_remote_mute(
        room_name=body.room_name,
        mute_all=body.mute_all,
        muted=body.muted
    )
