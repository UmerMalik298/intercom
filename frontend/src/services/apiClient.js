const DEFAULT_BACKEND =
  process.env.REACT_APP_BACKEND_URL ||
  (window.location.hostname === "localhost"
    ? "http://localhost:8000"
    : window.location.origin);

const TOKEN_KEY = "intercom_access_token";

export const apiClient = {
  baseUrl: DEFAULT_BACKEND,

  get accessToken() {
    return sessionStorage.getItem(TOKEN_KEY);
  },

  set accessToken(value) {
    if (value) sessionStorage.setItem(TOKEN_KEY, value);
    else sessionStorage.removeItem(TOKEN_KEY);
  },

  headers(extra = {}) {
    return {
      ...extra,
      ...(this.accessToken ? { Authorization: `Bearer ${this.accessToken}` } : {}),
    };
  },

  async securityStatus() {
    const res = await fetch(`${this.baseUrl}/api/health`);
    if (!res.ok) throw new Error("Backend health check failed");
    return res.json();
  },

  async login(email, password) {
    const res = await fetch(`${this.baseUrl}/api/auth/login`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email, password }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Login failed");
    this.accessToken = data.access_token;
    return data.user;
  },

  async me() {
    const res = await fetch(`${this.baseUrl}/api/auth/me`, { headers: this.headers() });
    if (!res.ok) throw new Error("Session is invalid or expired");
    return res.json();
  },

  logout() {
    this.accessToken = null;
  },

  async getRoomsStatus() {
    const res = await fetch(`${this.baseUrl}/api/rooms/status`, { headers: this.headers() });
    if (!res.ok) throw new Error(`Room status failed: ${res.status}`);
    return res.json();
  },

  async fetchToken(roomName, participantName = "technician-console", isTechnician = true) {
    const res = await fetch(`${this.baseUrl}/api/token`, {
      method: "POST",
      headers: this.headers({ "Content-Type": "application/json" }),
      body: JSON.stringify({
        room_name: roomName,
        participant_name: participantName,
        is_technician: isTechnician,
      }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || `Token request failed: ${res.status}`);
    return data;
  },

  async post(path, body) {
    const res = await fetch(`${this.baseUrl}${path}`, {
      method: "POST",
      headers: this.headers({ "Content-Type": "application/json" }),
      body: body ? JSON.stringify(body) : undefined,
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || `Request failed: ${res.status}`);
    return data;
  },

  broadcastToAll() {
    return this.post("/api/rooms/broadcast");
  },

  triggerEmergencyOverride() {
    return this.post("/api/rooms/emergency-override");
  },

  muteRoom(roomName, muted = true, muteAll = false) {
    return this.post("/api/rooms/mute", { room_name: roomName, muted, mute_all: muteAll });
  },
};
