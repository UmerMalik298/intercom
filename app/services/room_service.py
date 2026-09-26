import logging
from typing import List, Dict, Optional
from datetime import datetime, timezone
from app.db.supabase_client import supabase
from app.core.config import settings

logger = logging.getLogger(__name__)
TABLE = "rooms"

# Local in-memory store for on-premise / standalone execution without Supabase
_local_rooms: Dict[str, dict] = {}

def _generate_default_34_rooms() -> List[dict]:
    """Generates default 34 room entries (Room 01 to Room 34)."""
    rooms = []
    now = datetime.now(timezone.utc).isoformat()
    for i in range(1, settings.TOTAL_ROOMS + 1):
        num_str = f"{i:02d}"
        room_name = f"room-{i}"
        label = f"Room {num_str}"
        rooms.append({
            "id": str(i),
            "name": room_name,
            "label": label,
            "status": "offline",
            "created_at": now
        })
    return rooms

def init_local_rooms():
    """Initializes local room cache if empty."""
    global _local_rooms
    if not _local_rooms:
        for r in _generate_default_34_rooms():
            _local_rooms[r["name"]] = r

# Initialize at module load
init_local_rooms()

async def get_all_rooms() -> List[dict]:
    """Returns all 34 rooms from Supabase or local store."""
    if supabase is not None:
        try:
            res = supabase.table(TABLE).select("*").order("name").execute()
            if res.data and len(res.data) >= settings.TOTAL_ROOMS:
                return res.data
            elif res.data:
                await seed_34_rooms()
                res2 = supabase.table(TABLE).select("*").order("name").execute()
                return res2.data
            else:
                await seed_34_rooms()
                res2 = supabase.table(TABLE).select("*").order("name").execute()
                return res2.data
        except Exception as e:
            logger.warning(f"Failed to query Supabase ({e}). Using local store.")

    init_local_rooms()
    return sorted(
        list(_local_rooms.values()),
        key=lambda x: int(x["name"].split("-")[-1]) if x["name"].split("-")[-1].isdigit() else 999
    )

async def get_room_by_name(room_name: str) -> Optional[dict]:
    """Finds a single room by room_name (e.g. 'room-1')."""
    if supabase is not None:
        try:
            res = supabase.table(TABLE).select("*").eq("name", room_name).execute()
            if res.data:
                return res.data[0]
        except Exception as e:
            logger.warning(f"Supabase lookup error ({e}). Checking local store.")

    init_local_rooms()
    return _local_rooms.get(room_name)

async def create_room_record(room_name: str, label: str) -> dict:
    """Creates a new room record."""
    record = {
        "name": room_name,
        "label": label,
        "status": "offline",
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    if supabase is not None:
        try:
            res = supabase.table(TABLE).insert(record).execute()
            if res.data:
                return res.data[0]
        except Exception as e:
            logger.warning(f"Supabase insert error ({e}). Saving locally.")

    _local_rooms[room_name] = record
    return record

async def delete_room_record(room_name: str):
    """Deletes a room record."""
    if supabase is not None:
        try:
            supabase.table(TABLE).delete().eq("name", room_name).execute()
        except Exception as e:
            logger.warning(f"Supabase delete error: {e}")

    _local_rooms.pop(room_name, None)
    return {"message": f"Room {room_name} deleted"}

async def update_room_status(room_name: str, status: str) -> Optional[dict]:
    """Updates status ('online', 'offline', 'in-call', 'speaking') of a room."""
    if supabase is not None:
        try:
            res = supabase.table(TABLE).update({"status": status}).eq("name", room_name).execute()
            if res.data:
                return res.data[0]
        except Exception as e:
            logger.warning(f"Supabase update status error: {e}")

    if room_name in _local_rooms:
        _local_rooms[room_name]["status"] = status
        return _local_rooms[room_name]
    return None

async def seed_34_rooms() -> List[dict]:
    """Seeds exactly 34 rooms (room-1 to room-34) if they do not already exist."""
    defaults = _generate_default_34_rooms()
    if supabase is not None:
        try:
            existing_res = supabase.table(TABLE).select("name").execute()
            existing_names = {r["name"] for r in (existing_res.data or [])}
            to_insert = [r for r in defaults if r["name"] not in existing_names]
            if to_insert:
                clean_insert = [{"name": r["name"], "label": r["label"], "status": r["status"]} for r in to_insert]
                supabase.table(TABLE).insert(clean_insert).execute()
        except Exception as e:
            logger.error(f"Error seeding Supabase rooms: {e}")

    for r in defaults:
        if r["name"] not in _local_rooms:
            _local_rooms[r["name"]] = r

    return await get_all_rooms()