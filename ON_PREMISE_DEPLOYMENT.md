# On-Premise WebRTC Intercom System: Architecture & Deployment Guide

This document details the complete deployment, architectural design, network topology, and configuration for the **Hospital & MRI Push-to-Talk (PTT) Intercom System**.

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    subgraph Control_Room["Technician Control Room"]
        TechDash["Technician Dashboard\n(Web Application)\n- 34 Room Grid\n- Half-Duplex PTT\n- Spacebar Hotkey\n- Active Speaker Meter\n- Broadcast & Emergency"]
    end

    subgraph Infrastructure["Local Server / VM (On-Premise Docker Stack)"]
        Caddy["Caddy Reverse Proxy\nHTTPS (:8443) / WSS\nAuto-TLS Certificates"]
        Backend["FastAPI Backend (:8000)\n- 34 Room Presets\n- Token Issuer\n- Live Status API\n- Priority Overrides"]
        LiveKit["LiveKit SFU (:7880, :7881)\n- WebRTC Audio Routing\n- DTLS-SRTP Encryption\n- Low Latency Audio (<50ms)"]
        Coturn["Coturn STUN/TURN (:3478)\n- NAT Traversal\n- Relay for Shielded VLANs"]
        SIP["LiveKit SIP Bridge (:5060)\n- Hospital PBX Integration\n- Legacy Intercom Support"]
    end

    subgraph Patient_Rooms["Hospital Patient / MRI Isolation Rooms (1 to 34)"]
        Pi1["Room 01: Raspberry Pi\n- GPIO PTT Switch\n- USB/I2S Mic & Speaker\n- Headless Python Service"]
        Pi2["Room 02: Raspberry Pi\n- Headless Endpoint"]
        Pi34["Room 34: Raspberry Pi\n- Headless Endpoint"]
    end

    TechDash <-->|HTTPS / WSS| Caddy
    Caddy <--> Backend
    Caddy <--> LiveKit
    TechDash <-->|DTLS-SRTP Encrypted WebRTC| LiveKit
    LiveKit <-->|DTLS-SRTP Encrypted WebRTC| Pi1
    LiveKit <-->|DTLS-SRTP Encrypted WebRTC| Pi2
    LiveKit <-->|DTLS-SRTP Encrypted WebRTC| Pi34
    Coturn -.->|NAT Traversal Relay| LiveKit
    SIP <-->|SIP Trunk| LiveKit
```

---

## 🔒 Security & Encryption Architecture

### 1. Signaling Security (HTTPS & WSS)
- All browser and endpoint signaling traffic (room discovery, token exchange, and WebSocket connection) is encrypted with **TLS 1.3** using HTTPS and WSS.
- The on-premise **Caddy** reverse proxy provides internal self-signed TLS certificates for local IPs (e.g. `https://192.168.1.100:8443`) or hospital intranet domains (`intercom.local`), satisfying browser security requirements for microphone access (`navigator.mediaDevices.getUserMedia`).

### 2. Media Stream Encryption (DTLS-SRTP)
- In accordance with WebRTC standards (RFC 8827), all audio streams are encrypted end-to-end using **DTLS-SRTP** (Datagram Transport Layer Security - Secure Real-time Transport Protocol).
- Cryptographic keys are negotiated over DTLS; third parties cannot eavesdrop on medical examinations or patient voice communications.

---

## 🖥️ Technician Dashboard Features

1. **34 Available Rooms**:
   - Complete grid layout showing all 34 isolation rooms (`Room 01` to `Room 34`).
   - Quick search/filter bar and status tabs (All, Online, In-Call).
2. **Real-Time Presence Indicators**:
   - 🟢 **Online**: Patient endpoint (Raspberry Pi or browser) is connected and ready.
   - ⚪ **Offline**: Room endpoint is disconnected.
   - 🔵 **Connected**: Technician has an active one-to-one channel open.
   - 🔴 **Speaking**: Active audio transmission detected.
3. **Half-Duplex Push-to-Talk (PTT)**:
   - High-contrast tactile PTT button with hold-to-talk and toggle modes.
   - **Spacebar Hotkey**: Press and hold `[Spacebar]` anywhere to talk; release to listen.
   - Half-duplex muting prevents acoustic echo and feedback between room speakers and mics.
4. **Clear Return Audio**:
   - Audio from the patient microphone is decoded and played back via the technician's browser/speakers with high intelligibility.
5. **Active Speaker Indicator & VU Meter**:
   - Real-time visual audio level meters indicating both patient reception (RX) and technician transmission (TX).
6. **Global Broadcast Toggle**:
   - Broadcasts technician audio to all 34 rooms simultaneously.
7. **Emergency Priority Override**:
   - Instantly preempts any open channel, broadcasts emergency instructions across all 34 rooms, and issues an audible alert tone.
8. **Mute Controls**:
   - Lockable technician microphone mute and incoming patient speaker volume control.

---

## 🍓 Patient Side (Raspberry Pi Hardware Endpoint)

- **Headless Operation**: No GUI or user intervention required in the examination room.
- **Hardware PTT Button**: Connected to Raspberry Pi GPIO (Pin 11 / GPIO 17 with internal pull-up to GND).
- **Audio Output**: Connected to USB DAC, HiFiBerry amplifier, or intercom speaker.
- **Watchdog Auto-Recovery**: Reconnects within 4 seconds if power or network drops.
- **Service Integration**: Managed via Linux `systemd` daemon (`intercom-roomX.service`).

---

## 🚀 Quick Start Deployment Guide

### Option A: Local Network Docker Deployment (On-Premise)

```bash
# 1. Clone repository on the local on-premise server
git clone https://github.com/UmerMalik298/WebRTC-InterCom.git
cd WebRTC-InterCom

# 2. Copy and customize environment variables
cp .env.example .env

# 3. Launch Docker Compose stack
docker compose up -d

# 4. (Optional) Launch with SIP PBX Bridge support
docker compose --profile sip up -d
```

### Access URLs
- **Technician Dashboard**: `https://<SERVER-IP>:8443` or `http://localhost:3000`
- **Patient Browser Test Page**: `https://<SERVER-IP>:8443/patient.html?room=room-1`
- **Backend API Docs**: `http://<SERVER-IP>:8000/docs`

---

### Option B: Running Locally for Development

#### 1. Start FastAPI Backend:
```powershell
.\.venv\Scripts\activate
uvicorn app.main:app --reload --port 8000
```

#### 2. Start Frontend:
```bash
cd frontend/ptt-frontend
npm install
npm start
```

---

## 🌐 Network Firewall & Port Allocation

| Port | Protocol | Service | Description |
|---|---|---|---|
| `8443` | TCP | Caddy | HTTPS Web Dashboard & WSS Signaling |
| `8000` | TCP | FastAPI | REST API & Token Service |
| `7880` | TCP | LiveKit | Signaling & HTTP WebSockets |
| `7881` | TCP | LiveKit | WebRTC ICE over TCP fallback |
| `50000-50100` | UDP | LiveKit | WebRTC Audio Media Streams (DTLS-SRTP) |
| `3478` | UDP/TCP | Coturn | STUN/TURN NAT Traversal |
| `49152-49200` | UDP | Coturn | TURN Media Relay |
| `5060` | UDP/TCP | SIP Bridge | Hospital PBX Trunk Signaling (Optional) |
