# Hospital & MRI WebRTC Intercom System: Complete Project Guide & Terminology Explainer

> **Target Audience**: Anyone working on, maintaining, or evaluating this project. Written in plain English with clear diagrams, direct analogies, and concrete file references.

---

## Table of Contents
1. [The Big Picture: What is this project?](#1-the-big-picture-what-is-this-project)
2. [Demystifying Key Terms (What, Why, When, & Where)](#2-demystifying-key-terms-what-why-when--where)
   - [WebRTC](#a-webrtc-web-real-time-communication)
   - [STUN Server](#b-stun-server-session-traversal-utilities-for-nat)
   - [TURN Server](#c-turn-server-traversal-using-relays-around-nat)
   - [SFU (LiveKit) vs Mesh vs MCU](#d-sfu-selective-forwarding-unit--livekit)
   - [Signaling vs Media Stream](#e-signaling-handshake-vs-media-audio)
   - [DTLS-SRTP (Encryption)](#f-dtls-srtp-media-encryption)
   - [HTTPS / WSS (TLS Signaling)](#g-https-and-wss-secure-signaling)
   - [SIP Bridge](#h-sip-bridge-session-initiation-protocol)
   - [Half-Duplex vs Full-Duplex](#i-half-duplex-ptt-vs-full-duplex)
3. [Architecture Map: Where Everything Lives in this Repo](#3-architecture-map-where-everything-lives-in-this-repo)
4. [End-to-End Walkthrough: What Happens Under the Hood?](#4-end-to-end-walkthrough-what-happens-under-the-hood)
   - [Scenario A: Technician connects to Room 12 and speaks](#scenario-a-technician-connects-to-room-12-and-speaks)
   - [Scenario B: Patient speaks back (Clear Return Audio)](#scenario-b-patient-speaks-back-clear-return-audio)
   - [Scenario C: Global Broadcast to all 34 rooms](#scenario-c-global-broadcast-to-all-34-rooms)
   - [Scenario D: Emergency Override](#scenario-d-emergency-override)
5. [Quick Run & Test Cheat Sheet](#5-quick-run--test-cheat-sheet)

---

## 1. The Big Picture: What is this project?

### The Real-World Problem
In hospitals—especially in **MRI (Magnetic Resonance Imaging) suites** and **infectious disease isolation wards**:
- Patients are isolated in sealed, soundproof, and RF-shielded rooms (Faraday cages).
- Because of thick leaded glass and magnetic shielding, people cannot yell through walls or windows.
- MRI machines produce deafening acoustic noise (up to 110–120 dB).
- The medical technician sits outside in a control room and must clearly communicate with the patient inside.
- Normal phone calls or Zoom/Teams meetings don't work well here: they have high delay (latency), don't integrate with physical buttons, produce acoustic feedback loops, and rely on public internet clouds that violate strict medical data privacy (HIPAA/GDPR).

### What We Built
We created an **On-Premise, Ultra-Low-Latency WebRTC Push-to-Talk (PTT) Intercom System**:
1. **Technician Control Station (Web UI)**: A clean dark-mode dashboard displaying **34 patient rooms**. The technician can click any room, press and hold a **PTT button** (or hit **Spacebar**), speak to the patient, broadcast to all 34 rooms at once, or trigger an **Emergency Override**.
2. **Patient Side (Raspberry Pi Hardware Endpoint)**: A headless mini-computer placed in each room with an industrial PTT button (GPIO 17) and microphone/speaker. When the patient presses the button, their voice streams directly to the technician with crystal clarity.
3. **On-Premise Server Stack (LiveKit + Coturn + FastAPI + Caddy)**: A self-hosted media server and relay system that lives inside the hospital’s internal network, ensuring zero external cloud dependency and military-grade encryption (**DTLS-SRTP**).

---

## 2. Demystifying Key Terms (What, Why, When, & Where)

### A. WebRTC (Web Real-Time Communication)
- **What is it?** An open-source protocol and browser API that allows audio, video, and data to be streamed directly between devices with ultra-low latency (typically **< 50 milliseconds**).
- **Why do we use it?** Standard HTTP video/audio streaming (like YouTube or HLS) has a 3 to 10-second delay. In medical procedures, a 3-second delay could be dangerous. WebRTC is instantaneous and works in web browsers without downloading any plugins or software.
- **Where is it in our project?**
  - In [`PTTIntercom.jsx`](file:///C:/Users/Umer%20Farooq/source/repos/webRTC/WebRTC-InterCom/frontend/ptt-frontend/src/PTTIntercom.jsx) (Technician web app using `livekit-client`).
  - In [`patient_endpoint.py`](file:///C:/Users/Umer%20Farooq/source/repos/webRTC/WebRTC-InterCom/raspberry_pi/patient_endpoint.py) (Raspberry Pi using the `livekit` Python SDK).
  - In [`patient.html`](file:///C:/Users/Umer%20Farooq/source/repos/webRTC/WebRTC-InterCom/frontend/ptt-frontend/public/patient.html) (Browser testing client).

---

### B. STUN Server (Session Traversal Utilities for NAT)
- **What is it?** A lightweight address-discovery server. Think of it as a mirror. If you stand behind a router, your computer only knows its private IP (like `192.168.1.45`). When your computer pings the STUN server, the STUN server replies: *"Hey, out here on the network, your packets are coming from public/gateway IP `203.0.113.10` on port `54231`."*
- **Why do we use it?** For WebRTC endpoints to connect to each other or to the media server, they must know their reachable IP addresses and ports to establish a UDP media socket.
- **When is it used?** Only for 1 or 2 seconds during the initial connection handshake. Once the connection is made, STUN is no longer used.
- **Where is it in our project?**
  - Powered by **Coturn** on port `3478` in [`docker-compose.yml`](file:///C:/Users/Umer%20Farooq/source/repos/webRTC/WebRTC-InterCom/docker-compose.yml).
  - Configured in [`config/turnserver.conf`](file:///C:/Users/Umer%20Farooq/source/repos/webRTC/WebRTC-InterCom/config/turnserver.conf).

---

### C. TURN Server (Traversal Using Relays around NAT)
- **What is it?** A secure **media relay proxy**. If STUN fails because the network has strict firewalls, symmetric NAT, or segmented subnets (VLANs), devices cannot send UDP packets directly to each other. In that case, both devices connect to the TURN server, and the TURN server relays the audio packets between them.
- **Why do we use it?** In enterprise hospital environments, patient rooms and technician consoles are almost always placed on **different isolated subnets/VLANs** separated by corporate firewalls. Without a TURN server, approximately **15% to 25% of connections fail completely**. The TURN server guarantees a 100% connection success rate.
- **When is it used?** Automatically used as a fallback whenever direct UDP peer routing is blocked by a hospital firewall.
- **Where is it in our project?**
  - Provided by the **Coturn** container in [`docker-compose.yml`](file:///C:/Users/Umer%20Farooq/source/repos/webRTC/WebRTC-InterCom/docker-compose.yml).
  - Configured in [`config/turnserver.conf`](file:///C:/Users/Umer%20Farooq/source/repos/webRTC/WebRTC-InterCom/config/turnserver.conf).
  - Handed to clients by [`app/api/v1/routes/token.py`](file:///C:/Users/Umer%20Farooq/source/repos/webRTC/WebRTC-InterCom/app/api/v1/routes/token.py).

---

### D. SFU (Selective Forwarding Unit / LiveKit)
- **What is it?** A central WebRTC server that receives audio streams from senders and forwards them only to subscribed listeners.
- **Why not connect all 34 rooms peer-to-peer (Mesh)?**
  - In a "Mesh" architecture without a server, if technician broadcasts to 34 rooms, their computer must encode and upload 34 separate audio streams. A standard computer and Wi-Fi connection would immediately choke and drop packets.
  - With an **SFU (LiveKit)**, the technician uploads **one single audio stream** to LiveKit. LiveKit's high-performance server (written in Go) duplicates and forwards that audio to all 34 rooms simultaneously using minimal bandwidth.
- **Where is it in our project?**
  - In [`docker-compose.yml`](file:///C:/Users/Umer%20Farooq/source/repos/webRTC/WebRTC-InterCom/docker-compose.yml) (`livekit/livekit-server:latest`).
  - Configured in [`config/livekit.yaml`](file:///C:/Users/Umer%20Farooq/source/repos/webRTC/WebRTC-InterCom/config/livekit.yaml).

---

### E. Signaling (Handshake) vs Media (Audio)
WebRTC communication always happens in two separate phases:
1. **Signaling (The Setup Handshake)**:
   - "Hi, I am the technician. Can I join Room 04?"
   - "Here is your cryptographically signed token."
   - "Here are the network ports and IP addresses I can listen on."
   - Handled via **HTTP REST** and **WebSockets (WSS)**.
   - Handled by **FastAPI** (`app/api/v1/routes/token.py`) and **LiveKit Signaling** (port `7880`).
2. **Media (The Actual Voice Stream)**:
   - The microphone voice compressed with the Opus codec into continuous UDP packets.
   - Handled directly by **LiveKit SFU** over UDP ports `50000-50100`.

---

### F. DTLS-SRTP (Media Encryption)
- **What is it?**
  - **SRTP**: Secure Real-time Transport Protocol (encrypts the audio packets).
  - **DTLS**: Datagram Transport Layer Security (negotiates the secret encryption keys).
- **Why do we use it?** Hospital networks carry confidential patient conversations. If someone plugs a laptop into a wall jack in the hospital corridor and runs a packet sniffer (like Wireshark), they **cannot listen** to the intercom conversations because every audio packet is scrambled end-to-end with AES-128/256 bit encryption.
- **Where is it in our project?** Enforced natively by LiveKit in [`config/livekit.yaml`](file:///C:/Users/Umer%20Farooq/source/repos/webRTC/WebRTC-InterCom/config/livekit.yaml) (`enable_dtls: true`).

---

### G. HTTPS and WSS (Secure Signaling)
- **What is it?** Encrypted web traffic (port `8443` or `443`).
- **Why do we use it?** Web browsers (Google Chrome, Microsoft Edge, Mozilla Firefox, Apple Safari) have a strict security policy: **they will NOT allow any webpage to access the microphone (`getUserMedia`) unless the page is loaded over a secure HTTPS connection!**
- **Where is it in our project?**
  - Handled by the **Caddy** container in [`docker-compose.yml`](file:///C:/Users/Umer%20Farooq/source/repos/webRTC/WebRTC-InterCom/docker-compose.yml).
  - Configured in [`config/Caddyfile`](file:///C:/Users/Umer%20Farooq/source/repos/webRTC/WebRTC-InterCom/config/Caddyfile). Caddy automatically creates internal self-signed TLS certificates for local IPs (e.g. `https://192.168.1.100:8443`), so the technician dashboard loads securely with zero external certificates needed.

---

### H. SIP Bridge (Session Initiation Protocol)
- **What is it?** SIP is the standard protocol used by traditional VoIP desk phones, hospital PBX telephone systems (like Cisco CallManager, Avaya, Asterisk, or FreePBX), and wall-mounted intercom stations.
- **Why do we use it?** If a hospital already has physical SIP intercom hardware installed on room walls, they don't have to throw it away. The LiveKit SIP Bridge acts as a translator: it converts incoming SIP phone calls into modern WebRTC rooms.
- **Where is it in our project?**
  - Configured in [`config/sip.yaml`](file:///C:/Users/Umer%20Farooq/source/repos/webRTC/WebRTC-InterCom/config/sip.yaml).
  - Launched using the Docker Compose profile: `docker compose --profile sip up -d`.

---

### I. Half-Duplex (PTT) vs Full-Duplex
- **Full-Duplex (Normal Phone Call)**: Both parties can speak and hear simultaneously.
  - *Problem in MRI/Intercom rooms*: When patient room speakers are playing technician audio, the patient's sensitive ceiling/boundary microphone picks up that speaker sound and feeds it right back. This creates a deafening, piercing acoustic squeal (feedback loop).
- **Half-Duplex (Push-to-Talk / Walkie-Talkie)**:
  - When the Technician holds the PTT button, their microphone is live, and the patient return speaker is automatically ducked/muted.
  - When the Technician releases the button, their microphone is immediately muted, and the patient room's microphone opens up so the technician hears the patient's voice clearly.
  - No acoustic loops, zero feedback screech.

---

## 3. Architecture Map: Where Everything Lives in this Repo

```
WebRTC-InterCom/
│
├── app/                                 <-- FASTAPI BACKEND (Signaling & Management)
│   ├── api/v1/routes/
│   │   ├── rooms.py                     <-- 34 rooms API, real-time status, broadcast, emergency
│   │   └── token.py                     <-- Issues cryptographic JWT tokens for WebRTC
│   ├── core/
│   │   └── config.py                    <-- Settings & env configuration (with fallback defaults)
│   ├── db/
│   │   └── supabase_client.py           <-- Supabase client (graceful local fallback if offline)
│   ├── models/
│   │   ├── room.py                      <-- Pydantic schemas (RoomLiveStatus, MuteRoomBody)
│   │   └── token.py                     <-- TokenRequest & TokenResponse models
│   ├── services/
│   │   ├── livekit_service.py           <-- LiveKit API client, JWT generator, live presence inspector
│   │   └── room_service.py              <-- Auto-seeds & manages all 34 rooms (Room 01 to Room 34)
│   └── main.py                          <-- Server entrypoint with lifespan startup auto-seeder
│
├── frontend/ptt-frontend/               <-- TECHNICIAN DASHBOARD (React Application)
│   ├── public/
│   │   ├── patient.html                 <-- Web patient endpoint (2-way audio & 34-room selector)
│   │   └── index.html
│   └── src/
│       ├── PTTIntercom.jsx              <-- The Main Technician Console (34-room grid, PTT button,
│       │                                    Spacebar hotkey, VU meters, broadcast & emergency)
│       ├── App.js                       <-- Renders PTTIntercom component
│       └── index.css                    <-- Dark theme styling and pulse animations
│
├── raspberry_pi/                        <-- PATIENT SIDE HARDWARE ENDPOINT
│   ├── patient_endpoint.py              <-- Headless Python WebRTC client (LiveKit + ALSA audio)
│   │                                        with GPIO 17 button debounce & simulated desktop mode
│   ├── intercom.service                 <-- Linux systemd service for 24/7 autonomous boot
│   ├── setup.sh                         <-- 1-command installer script for Raspberry Pi OS
│   ├── requirements.txt                 <-- Python dependencies for Raspberry Pi
│   └── README.md                        <-- Hardware wiring diagrams & pinout
│
├── config/                              <-- ON-PREMISE INFRASTRUCTURE CONFIGURATIONS
│   ├── livekit.yaml                     <-- LiveKit SFU server configuration (DTLS-SRTP, port ranges)
│   ├── turnserver.conf                  <-- Coturn STUN/TURN server configuration (NAT traversal)
│   ├── Caddyfile                        <-- Caddy reverse proxy for automated HTTPS & WSS TLS
│   └── sip.yaml                         <-- LiveKit SIP Bridge configuration for hospital PBX
│
├── tests/                               <-- AUTOMATED TEST SUITE
│   ├── test_api.py                      <-- Integration tests for FastAPI endpoints (HTTP status, mute)
│   └── test_intercom.py                 <-- Unit tests (34 rooms generation, room lookup, JWT tokens)
│
├── docker-compose.yml                   <-- Orchestrates LiveKit + Coturn + Backend + Caddy + SIP
├── Dockerfile                           <-- Container build definition for FastAPI backend
├── .env.example                         <-- Template for environment variables
└── ON_PREMISE_DEPLOYMENT.md             <-- Comprehensive deployment & firewall documentation
```

---

## 4. End-to-End Walkthrough: What Happens Under the Hood?

### Scenario A: Technician connects to Room 12 and speaks
```mermaid
sequenceDiagram
    autonumber
    actor Tech as Technician (Browser)
    participant Back as FastAPI Backend (:8000)
    participant SFU as LiveKit SFU (:7880)
    actor Pi as Patient (Raspberry Pi Room 12)

    Tech->>Back: POST /api/token {room: "room-12", role: "technician"}
    Back-->>Tech: Returns JWT token + LiveKit WSS URL
    Tech->>SFU: Connects via WSS (wss://server:8443) using JWT
    SFU-->>Tech: Connection established (DTLS-SRTP encrypted)
    Note over Tech: Mic is initially MUTED (Listening mode)
    Tech->>Tech: Holds [Spacebar] or clicks PTT button
    Note over Tech: Technician mic un-mutes
    Tech->>SFU: Streams voice UDP packets (Opus, DTLS-SRTP)
    SFU->>Pi: Forwards voice stream to Room 12 speaker
    Tech->>Tech: Releases [Spacebar]
    Note over Tech: Technician mic mutes again
```

1. **Room Selection**: In `PTTIntercom.jsx`, the technician clicks **Room 12**.
2. **Token Fetch**: The browser makes a `POST /api/token` request to FastAPI. FastAPI uses `generate_token()` in `livekit_service.py` to sign a JWT containing permission to join `room-12`.
3. **WebRTC Handshake**: The browser connects to LiveKit on port `7880`. DTLS-SRTP negotiates keys, establishing a secure UDP audio pipe.
4. **Push-to-Talk Transmission**:
   - The technician holds the tactile PTT button or presses **Spacebar**.
   - `audioTrackRef.current.unmute()` is called.
   - The technician's voice is captured from the mic, encoded to Opus, and sent over UDP to LiveKit.
   - LiveKit immediately forwards the audio packets to the Raspberry Pi in Room 12.
   - The Raspberry Pi plays the voice through the room's amplifier/speaker.
5. **Release**: The technician releases the button/Spacebar. Mic mutes immediately.

---

### Scenario B: Patient speaks back (Clear Return Audio)
1. In Room 12, the patient presses the physical hardware button wired to **GPIO 17**.
2. `patient_endpoint.py` receives the hardware trigger.
3. The Raspberry Pi un-mutes its microphone track and streams audio to LiveKit.
4. LiveKit forwards the audio to the technician's browser.
5. In `PTTIntercom.jsx`, the `RoomEvent.TrackSubscribed` listener receives the audio track, attaches it to the `<audio>` element, and the technician hears the patient's voice clearly.
6. The green **Patient Return Audio (RX)** VU meter bar lights up on the technician dashboard.

---

### Scenario C: Global Broadcast to all 34 rooms
1. The technician clicks **📢 Broadcast All**.
2. The browser calls `POST /api/rooms/broadcast` on the backend.
3. FastAPI uses LiveKit Server API to send a high-reliability data packet to all 34 rooms.
4. Concurrently, the technician dashboard connects an audio track to all 34 rooms.
5. The technician's voice is played across every speaker simultaneously in all 34 rooms.

---

### Scenario D: Emergency Override
1. The technician hits the red **🚨 Emergency Override** button.
2. The browser generates a rapid dual-frequency alarm tone using the browser's Web Audio API.
3. FastAPI sends an `emergency_override` critical packet to all 34 rooms.
4. Raspberry Pi endpoints immediately cut off any patient microphones and prepare speakers.
5. Emergency instructions from the technician override all other audio channels.

---

## 5. Quick Run & Test Cheat Sheet

### How to test locally right now (on this PC)

#### Step 1: Run the Backend (FastAPI)
```powershell
.\.venv\Scripts\activate
uvicorn app.main:app --port 8000 --reload
```
- Open in browser: `http://localhost:8000/docs` (interactive Swagger UI showing all endpoints).

#### Step 2: Run the Technician Dashboard (React)
```bash
cd frontend/ptt-frontend
npm start
```
- Opens automatically at `http://localhost:3000`.
- You will see the **34 isolation rooms grid** (Room 01 to Room 34), search filter, PTT button, broadcast, and emergency controls.

#### Step 3: Run the Patient Test Page
Open a new browser tab or phone:
`http://localhost:3000/patient.html?room=room-1`
- Select any room (1 to 34).
- Click **Connect**.
- Tap the yellow button to enable audio.
- Test talking back and forth between the two tabs:
  - In Tab 1 (Technician): Select Room 01, hold **Spacebar**, and speak.
  - In Tab 2 (Patient): Hold the blue **HOLD TO TALK** button (or Spacebar) to talk back.

#### Step 4: Run Automated Tests
```powershell
.\.venv\Scripts\pytest.exe -v
```
All 9 automated unit and API integration tests will run and pass.

---

### How to run the On-Premise Server Stack (Docker)
When ready to deploy on the hospital host machine:
```bash
# 1. Copy environment variables
cp .env.example .env

# 2. Start all services (LiveKit, Coturn, Backend, Caddy HTTPS)
docker compose up -d

# 3. (Optional) Start with legacy SIP hardware PBX bridge
docker compose --profile sip up -d
```
All services start up isolated, resilient, and ready for 24/7 hospital operation.
