// frontend/src/services/apiClient.js
const DEFAULT_BACKEND =
  process.env.REACT_APP_BACKEND_URL ||
  (window.location.hostname === "localhost"
    ? "http://localhost:8000"
    : window.location.origin);

export const apiClient = {
  baseUrl: DEFAULT_BACKEND,

  async getRoomsStatus() {
    try {
      const res = await fetch(`${this.baseUrl}/api/rooms/status`);
      if (!res.ok) throw new Error(`HTTP error ${res.status}`);
      return await res.json();
    } catch (err) {
      // Fallback to basic /rooms
      const res2 = await fetch(`${this.baseUrl}/api/rooms`);
      return await res2.json();
    }
  },

  async fetchToken(roomName, participantName = "technician-console", isTechnician = true) {
    const res = await fetch(`${this.baseUrl}/api/token`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        room_name: roomName,
        participant_name: participantName,
        is_technician: isTechnician,
      }),
    });
    if (!res.ok) throw new Error(`Token request failed: ${res.statusText}`);
    return await res.json();
  },

  async broadcastToAll() {
    const res = await fetch(`${this.baseUrl}/api/rooms/broadcast`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
    });
    return await res.json();
  },

  async triggerEmergencyOverride() {
    const res = await fetch(`${this.baseUrl}/api/rooms/emergency-override`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
    });
    return await res.json();
  },

  async muteRoom(roomName, muted = true, muteAll = false) {
    const res = await fetch(`${this.baseUrl}/api/rooms/mute`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        room_name: roomName,
        muted,
        mute_all: muteAll,
      }),
    });
    return await res.json();
  }
};
