import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app

@pytest.mark.asyncio
async def test_root_endpoint():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        res = await client.get("/")
        assert res.status_code == 200
        data = res.json()
        assert data["total_rooms"] == 34
        assert "PTT Backend Running" in data["status"]

@pytest.mark.asyncio
async def test_get_rooms_list():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        res = await client.get("/api/rooms")
        assert res.status_code == 200
        data = res.json()
        assert data["total"] == 34
        assert len(data["rooms"]) == 34

@pytest.mark.asyncio
async def test_get_rooms_status():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        res = await client.get("/api/rooms/status")
        assert res.status_code == 200
        data = res.json()
        assert "rooms" in data
        assert "summary" in data
        assert data["summary"]["total"] == 34

@pytest.mark.asyncio
async def test_token_endpoint():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        res = await client.post("/api/token", json={
            "room_name": "room-1",
            "participant_name": "technician-test",
            "is_technician": True
        })
        assert res.status_code == 200
        data = res.json()
        assert "token" in data
        assert "livekit_url" in data

@pytest.mark.asyncio
async def test_development_principal_endpoint():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        res = await client.get("/api/auth/me")
        assert res.status_code == 200
        assert res.json()["role"] == "admin"

@pytest.mark.asyncio
async def test_mute_endpoint():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        res = await client.post("/api/rooms/mute", json={
            "room_name": "room-1",
            "muted": True
        })
        assert res.status_code == 200
        data = res.json()
        assert "Mute state set" in data["message"]
