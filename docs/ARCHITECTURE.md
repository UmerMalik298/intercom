# Clean Architecture & System Design Guide

> **Comparison to .NET Clean Architecture**: In enterprise .NET solutions (like ASP.NET Core with Clean Architecture), systems are organized into **Domain**, **Application**, **Infrastructure**, and **Presentation/Web API** layers with strict dependency inversion (the Dependency Rule). This document explains how this project mirrors that exact architectural discipline in Python & modern WebRTC.

---

## 🏛️ Architectural Overview

```
                      +-----------------------------------+
                      |        Presentation Layer         |
                      |  (FastAPI REST API / WebSockets)  |
                      +-----------------+-----------------+
                                        | (calls)
                                        v
                      +-----------------+-----------------+
                      |        Application Layer          |
                      |   (Use Cases / Orchestration)     |
                      +-----------------+-----------------+
                                        | (depends on)
                                        v
                      +-----------------+-----------------+
                      |          Domain Layer             |
                      | (Entities / Interfaces / Rules)   |
                      +-----------------+-----------------+
                                        ^ (implements)
                                        |
                      +-----------------+-----------------+
                      |       Infrastructure Layer        |
                      | (LiveKit SFU / Supabase / InMemory|
                      +-----------------------------------+
```

---

## 📦 Layer-by-Layer Breakdown

### 1. Domain Layer (`backend/src/domain/`)
The **heart** of the software. Contains enterprise business concepts, domain entities, value objects, domain exceptions, and abstract contracts (ports). It has **zero dependencies** on external frameworks (no FastAPI, no database libraries, no LiveKit SDK).

- **Entities**:
  - `Room`: Represents an isolation room entity with domain state methods (`mark_online()`, `mark_in_call()`, `mark_speaking()`, `mark_offline()`).
  - `Participant`: Represents a person or hardware client connected to an intercom channel (`technician`, `patient`).
- **Interfaces (Ports)**:
  - `IRoomRepository`: Contract for storing, retrieving, deleting, and seeding rooms.
  - `IMediaServerGateway`: Contract for generating tokens, creating rooms, broadcasting data, and reading live presence.
- **Domain Exceptions**:
  - `RoomNotFoundException`, `RoomAlreadyExistsException`, `MediaGatewayException`.

---

### 2. Application Layer (`backend/src/application/`)
Contains application-specific business logic, orchestration use cases, and Data Transfer Objects (DTOs).

- **Use Case Services**:
  - `RoomApplicationService`: Orchestrates retrieving all 34 rooms, querying live presence from the media server, reconciling real-time online/offline states, creating custom rooms, and pre-seeding the 34 standard rooms.
  - `IntercomCallService`: Orchestrates issuing cryptographic tokens, sending global broadcast packets, triggering emergency overrides, and executing remote mute commands.
- **Data Transfer Objects (DTOs)**:
  - Strongly typed Pydantic models for inputs and outputs (`RoomDTO`, `RoomsStatusResponseDTO`, `TokenRequestDTO`, `TokenResponseDTO`, `MuteRequestDTO`).

---

### 3. Infrastructure Layer (`backend/src/infrastructure/`)
Contains all external adapters, framework implementations, third-party integrations, and configuration settings.

- **Persistence Implementations (`infrastructure/persistence/`)**:
  - `InMemoryRoomRepository`: High-performance, thread-safe in-memory store pre-seeded with 34 rooms. Ideal for zero-dependency local network and offline operation.
  - `SupabaseRoomRepository`: Cloud PostgreSQL implementation using Supabase with automatic, transparent fallback to `InMemoryRoomRepository` if credentials are not provided or the network is offline.
- **Media Gateway (`infrastructure/livekit/`)**:
  - `LiveKitMediaGateway`: Adapter implementing `IMediaServerGateway` using LiveKit Server SDK (`LiveKitAPI`, `AccessToken`).
- **Settings (`infrastructure/config/`)**:
  - `AppSettings`: Type-safe configuration loaded from `.env` using Pydantic Settings.

---

### 4. Presentation Layer (`backend/src/presentation/`)
The delivery mechanism exposing HTTP REST and WebSocket APIs to the frontend and edge devices.

- **Dependency Injection (IoC Container) (`presentation/api/dependencies.py`)**:
  - Similar to `IServiceCollection` / `AddScoped` in .NET Core.
  - Injects `IRoomRepository` and `IMediaServerGateway` into `RoomApplicationService` and `IntercomCallService`.
  - Routes request dependencies via FastAPI's `Depends()`.
- **API Routers (`presentation/api/v1/`)**:
  - `rooms_router.py`: Exposes `/api/rooms`, `/api/rooms/status`, `/api/rooms/seed`, `/api/rooms/broadcast`, `/api/rooms/emergency-override`, `/api/rooms/mute`.
  - `token_router.py`: Exposes `/api/token`.
  - `health_router.py`: Exposes `/api/health`.
- **App Factory (`presentation/app.py`)**:
  - Configures CORS, sets up the startup lifespan room-seeding routine, and mounts the routers.

---

## 🎨 Frontend Architecture (`frontend/src/`)
Refactored from a single monolithic file into modular, single-responsibility components and custom React hooks:

```
frontend/src/
├── components/
│   ├── Header/          <-- System title, stats pill, broadcast & emergency triggers
│   ├── Banners/         <-- High-priority alert bars (Emergency & Broadcast)
│   ├── RoomGrid/        <-- 34 rooms search, All/Online/In-Call filter tabs, and RoomCards
│   ├── Workstation/     <-- Active room console: AudioMeters (VU), PTTButton, AudioControls
│   └── Footer/          <-- System status bar with active backend URL and hotkey indicator
├── hooks/
│   ├── useRoomStatus.js <-- Polling & live room presence manager
│   └── useSpacebarPTT.js<-- Global Spacebar push-to-talk keyboard hook
├── services/
│   └── apiClient.js     <-- Clean HTTP REST client
└── PTTIntercom.jsx      <-- Master component coordinating state and WebRTC audio
```

---

## 🍓 Edge & Hardware Architecture (`devices/raspberry_pi/`)
- Dedicated headless Python client for Raspberry Pi 3B+, 4B, 5, or Zero 2W.
- **Hardware Integration**:
  - Push-to-Talk button connected to **GPIO 17** (Pin 11) with internal pull-up and hardware debounce.
  - Audio output via ALSA (USB DAC, amplifier, or 3.5mm jack).
  - WebRTC audio stream published directly to LiveKit SFU (DTLS-SRTP encrypted).
- **Service Management**:
  - Linux `systemd` daemon (`intercom.service`) ensuring 24/7 autonomous operation and auto-recovery on boot.
- **Desktop Simulator**:
  - Flag `--mock-gpio` allows full software simulation on laptops without physical hardware.

---

## 🐳 On-Premise Infrastructure (`infrastructure/docker/`)
- `docker-compose.yml`:
  - **LiveKit SFU**: Port `7880` (WSS/HTTP), `7881` (TCP), `50000-50100` (UDP Media).
  - **Coturn STUN/TURN**: Port `3478` (STUN/TURN UDP/TCP), `49152-49200` (Relay).
  - **FastAPI Backend**: Port `8000`.
  - **Caddy Reverse Proxy**: Port `8443` (Automatic self-signed TLS/HTTPS for local IP).
  - **LiveKit SIP Bridge**: Port `5060` (Optional legacy PBX support).
