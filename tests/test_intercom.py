import pytest
from app.services.room_service import get_all_rooms, get_room_by_name, seed_34_rooms
from app.services.livekit_service import generate_token

@pytest.mark.asyncio
async def test_34_rooms_generated():
    """Verify that exactly 34 rooms are available."""
    rooms = await get_all_rooms()
    assert len(rooms) == 34, f"Expected 34 rooms, got {len(rooms)}"
    
    # Check naming conventions
    assert rooms[0]["name"] == "room-1"
    assert rooms[0]["label"] == "Room 01"
    assert rooms[33]["name"] == "room-34"
    assert rooms[33]["label"] == "Room 34"

@pytest.mark.asyncio
async def test_get_room_by_name():
    """Verify retrieval of specific rooms."""
    room = await get_room_by_name("room-12")
    assert room is not None
    assert room["name"] == "room-12"
    assert room["label"] == "Room 12"

def test_token_generation_technician():
    """Verify that technician token generates valid JWT string."""
    token = generate_token(room_name="room-5", participant_name="tech-console", is_technician=True)
    assert isinstance(token, str)
    assert len(token) > 50

def test_token_generation_patient():
    """Verify that patient token generates valid JWT string."""
    token = generate_token(room_name="room-5", participant_name="patient-room-5", is_technician=False)
    assert isinstance(token, str)
    assert len(token) > 50
