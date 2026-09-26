import json
import logging
from typing import List
from fastapi import APIRouter, HTTPException
from livekit.api import LiveKitAPI, CreateRoomRequest
from livekit.api.room_service import SendDataRequest
from app.core.config import settings
from app.models.room import CreateRoomBody, MuteRoomBody
from app.services.room_service import (
    get_all_rooms, get_room_by_name,
    create_room_record, delete_room_record, seed_34_rooms
)
from app.services.livekit_service import get_live_rooms_status

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/rooms")
async def list_rooms():
    """Lists all rooms (ensures 34 rooms exist)."""
    rooms = await get_all_rooms()
    return {"rooms": rooms, "total": len(rooms)}


@router.get("/rooms/status")
async def get_rooms_status():
    """
    Returns real-time status of all 34 rooms by merging DB/local records
    with live participant data from the LiveKit media server.
    """
    rooms = await get_all_rooms()
    live_status = await get_live_rooms_status()

    detailed_rooms = []
    total_online = 0
    total_in_call = 0

    for room in rooms:
        name = room["name"]
        live = live_status.get(name, {})
        is_online = live.get("online", False) or room.get("status") == "online"
        is_in_call = live.get("in_call", False)
        is_speaking = live.get("speaking", False)
        num_participants = live.get("num_participants", 0)

        if is_online:
            total_online += 1
        if is_in_call:
            total_in_call += 1

        status_str = "in-call" if is_in_call else ("online" if is_online else "offline")

        detailed_rooms.append({
            "id": room.get("id"),
            "name": name,
            "label": room.get("label", name.replace("-", " ").title()),
            "status": status_str,
            "online": is_online,
            "in_call": is_in_call,
            "speaking": is_speaking,
            "num_participants": num_participants,
            "active_speakers": live.get("active_speakers", [])
        })

    return {
        "rooms": detailed_rooms,
        "summary": {
            "total": len(detailed_rooms),
            "online": total_online,
            "in_call": total_in_call,
            "offline": len(detailed_rooms) - total_online
        }
    }


@router.post("/rooms/seed")
async def seed_rooms():
    """Forces seeding of the standard 34 MRI/Patient intercom rooms."""
    rooms = await seed_34_rooms()
    return {"message": "Seeded 34 intercom rooms successfully", "count": len(rooms), "rooms": rooms}


@router.post("/rooms/create")
async def create_room(body: CreateRoomBody):
    existing = await get_room_by_name(body.room_name)
    if existing:
        raise HTTPException(status_code=400, detail="Room already exists")

    try:
        api = LiveKitAPI(settings.LIVEKIT_URL, settings.LIVEKIT_API_KEY, settings.LIVEKIT_API_SECRET)
        try:
            await api.room.create_room(CreateRoomRequest(name=body.room_name))
        finally:
            await api.aclose()
    except Exception as e:
        logger.warning(f"Could not create room in LiveKit directly: {e}")

    label = body.label or body.room_name.replace("-", " ").title()
    room = await create_room_record(body.room_name, label)
    return {"message": f"Room {body.room_name} created", "room": room}


@router.delete("/rooms/{room_name}")
async def delete_room(room_name: str):
    existing = await get_room_by_name(room_name)
    if not existing:
        raise HTTPException(status_code=404, detail="Room not found")
    await delete_room_record(room_name)
    return {"message": f"Room {room_name} deleted"}


@router.post("/rooms/broadcast")
async def broadcast_to_all():
    """Broadcasts a notification message to all 34 rooms via LiveKit Data Channel."""
    rooms = await get_all_rooms()
    if not rooms:
        return {"message": "No rooms available", "rooms_notified": 0}

    errors = []
    notified = 0

    try:
        api = LiveKitAPI(settings.LIVEKIT_URL, settings.LIVEKIT_API_KEY, settings.LIVEKIT_API_SECRET)
        try:
            for room in rooms:
                try:
                    await api.room.send_data(SendDataRequest(
                        room=room["name"],
                        data=json.dumps({
                            "type": "broadcast",
                            "message": "Global Broadcast Active from Technician Console",
                            "priority": "normal"
                        }).encode(),
                        reliable=True,
                        destination_identities=[],
                    ))
                    notified += 1
                except Exception as e:
                    errors.append(f"{room['name']}: {str(e)}")
        finally:
            await api.aclose()
    except Exception as ex:
        errors.append(f"LiveKit server connection error: {str(ex)}")

    return {
        "message": "Broadcast sent" if not errors else "Partial broadcast",
        "rooms_notified": notified,
        "total_rooms": len(rooms),
        "errors": errors
    }


@router.post("/rooms/emergency-override")
async def emergency_override():
    """
    Sends emergency override signal to all 34 rooms.
    Instructs endpoints to mute patient microphones, open speaker channels, and sound emergency alert.
    """
    rooms = await get_all_rooms()
    if not rooms:
        return {"message": "No rooms available", "rooms_notified": 0}

    errors = []
    notified = 0

    try:
        api = LiveKitAPI(settings.LIVEKIT_URL, settings.LIVEKIT_API_KEY, settings.LIVEKIT_API_SECRET)
        try:
            for room in rooms:
                try:
                    await api.room.send_data(SendDataRequest(
                        room=room["name"],
                        data=json.dumps({
                            "type": "emergency_override",
                            "priority": "critical",
                            "action": "mute_mic_open_speaker",
                            "alert_sound": True
                        }).encode(),
                        reliable=True,
                        destination_identities=[],
                    ))
                    notified += 1
                except Exception as e:
                    errors.append(f"{room['name']}: {str(e)}")
        finally:
            await api.aclose()
    except Exception as ex:
        errors.append(f"LiveKit server connection error: {str(ex)}")

    return {
        "message": "Emergency override broadcast sent",
        "rooms_notified": notified,
        "total_rooms": len(rooms),
        "errors": errors
    }


@router.post("/rooms/mute")
async def mute_rooms(body: MuteRoomBody):
    """
    Sends mute command to a specific room or all rooms.
    """
    rooms = [await get_room_by_name(body.room_name)] if body.room_name and not body.mute_all else await get_all_rooms()
    notified = 0
    errors = []

    try:
        api = LiveKitAPI(settings.LIVEKIT_URL, settings.LIVEKIT_API_KEY, settings.LIVEKIT_API_SECRET)
        try:
            for room in rooms:
                if not room:
                    continue
                try:
                    await api.room.send_data(SendDataRequest(
                        room=room["name"],
                        data=json.dumps({
                            "type": "remote_mute",
                            "muted": body.muted,
                            "target": "patient"
                        }).encode(),
                        reliable=True,
                        destination_identities=[],
                    ))
                    notified += 1
                except Exception as e:
                    errors.append(f"{room['name']}: {str(e)}")
        finally:
            await api.aclose()
    except Exception as ex:
        errors.append(f"LiveKit server connection error: {str(ex)}")

    return {
        "message": f"Mute state set to {body.muted}",
        "rooms_notified": notified,
        "errors": errors
    }