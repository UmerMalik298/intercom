import pytest
from backend.src.domain.entities.room import Room, RoomStatus
from backend.src.domain.entities.participant import Participant, ParticipantRole
from backend.src.infrastructure.persistence.in_memory_repo import InMemoryRoomRepository
from backend.src.application.services.room_service import RoomApplicationService
from backend.src.application.services.intercom_service import IntercomCallService
from backend.src.application.dtos.token_dtos import TokenRequestDTO
from backend.src.domain.entities.security import SecurityPrincipal, UserRole
from backend.src.domain.interfaces.media_gateway import IMediaServerGateway

class MockMediaGateway(IMediaServerGateway):
    def generate_token(self, room_name: str, participant_identity: str, is_technician: bool = False) -> str:
        return f"mock_jwt_token_for_{participant_identity}_in_{room_name}"

    async def create_room(self, room_name: str) -> bool:
        return True

    async def get_live_presence(self):
        return {
            "room-1": {"online": True, "in_call": False, "speaking": False, "num_participants": 1},
            "room-2": {"online": True, "in_call": True, "speaking": True, "num_participants": 2, "active_speakers": ["tech"]}
        }

    async def broadcast_data(self, target_rooms, payload):
        return len(target_rooms)

def test_domain_room_entity_lifecycle():
    room = Room(name="room-1", label="Room 01")
    assert room.status == RoomStatus.OFFLINE
    room.mark_online()
    assert room.status == RoomStatus.ONLINE
    room.mark_in_call()
    assert room.status == RoomStatus.IN_CALL
    room.mark_speaking()
    assert room.status == RoomStatus.SPEAKING

def test_domain_participant_entity():
    p = Participant(identity="patient-room-1", room_name="room-1", role=ParticipantRole.PATIENT)
    assert p.role == ParticipantRole.PATIENT
    assert p.identity == "patient-room-1"

def test_role_based_room_assignment():
    technician = SecurityPrincipal(
        subject="user-1",
        role=UserRole.TECHNICIAN,
        display_name="Tech One",
        assigned_rooms=["room-1", "room-2"],
    )
    assert technician.can_operate_console is True
    assert technician.can_access_room("room-2") is True
    assert technician.can_access_room("room-3") is False

@pytest.mark.asyncio
async def test_in_memory_repository_crud():
    repo = InMemoryRoomRepository(pre_seed=True, total_rooms=34)
    rooms = await repo.get_all()
    assert len(rooms) == 34
    assert rooms[0].name == "room-1"
    assert rooms[33].name == "room-34"

    # Status update
    updated = await repo.update_status("room-5", RoomStatus.ONLINE)
    assert updated is not None
    assert updated.status == RoomStatus.ONLINE

@pytest.mark.asyncio
async def test_room_application_service_realtime_status():
    repo = InMemoryRoomRepository(pre_seed=True, total_rooms=34)
    gateway = MockMediaGateway()
    service = RoomApplicationService(room_repo=repo, media_gateway=gateway)

    status_resp = await service.get_realtime_status()
    assert status_resp.summary.total == 34
    assert status_resp.summary.online >= 2
    assert status_resp.summary.in_call >= 1

    # Check Room 1
    r1 = next(r for r in status_resp.rooms if r.name == "room-1")
    assert r1.online is True
    assert r1.status == "online"

    # Check Room 2
    r2 = next(r for r in status_resp.rooms if r.name == "room-2")
    assert r2.in_call is True
    assert r2.speaking is True

def test_intercom_call_service_token_issuance():
    repo = InMemoryRoomRepository(pre_seed=True, total_rooms=34)
    gateway = MockMediaGateway()
    service = IntercomCallService(
        room_repo=repo,
        media_gateway=gateway,
        livekit_url="ws://localhost:7880",
        ice_servers=[{"urls": "stun:localhost:3478"}]
    )

    req = TokenRequestDTO(room_name="room-10", participant_name="tech-1", is_technician=True)
    resp = service.issue_token(req)
    assert resp.token == "mock_jwt_token_for_tech-1_in_room-10"
    assert resp.livekit_url == "ws://localhost:7880"
    assert resp.ice_servers is not None

def test_token_uses_authorized_identity_and_e2ee_key():
    repo = InMemoryRoomRepository(pre_seed=True, total_rooms=34)
    gateway = MockMediaGateway()
    service = IntercomCallService(repo, gateway, "wss://intercom.local")
    principal = SecurityPrincipal(
        subject="user-123",
        role=UserRole.TECHNICIAN,
        display_name="MRI Technician",
        assigned_rooms=["room-4"],
    )
    response = service.issue_token(
        TokenRequestDTO(room_name="room-4", participant_name="spoofed", is_technician=False),
        principal=principal,
        e2ee_master_key="a-secure-master-key-used-only-for-tests",
    )
    assert "technician-user-123" in response.token
    assert response.e2ee_enabled is True
    assert len(response.e2ee_key) == 64

def test_token_rejects_unassigned_room():
    repo = InMemoryRoomRepository(pre_seed=True, total_rooms=34)
    service = IntercomCallService(repo, MockMediaGateway(), "ws://localhost:7880")
    principal = SecurityPrincipal(
        subject="user-123",
        role=UserRole.TECHNICIAN,
        display_name="MRI Technician",
        assigned_rooms=["room-1"],
    )
    with pytest.raises(PermissionError):
        service.issue_token(
            TokenRequestDTO(room_name="room-9", participant_name="spoofed", is_technician=True),
            principal=principal,
        )

@pytest.mark.asyncio
async def test_intercom_broadcast_and_emergency():
    repo = InMemoryRoomRepository(pre_seed=True, total_rooms=34)
    gateway = MockMediaGateway()
    service = IntercomCallService(
        room_repo=repo,
        media_gateway=gateway,
        livekit_url="ws://localhost:7880"
    )

    b_res = await service.broadcast_to_all_rooms()
    assert b_res["rooms_notified"] == 34

    e_res = await service.trigger_emergency_override()
    assert e_res["rooms_notified"] == 34
