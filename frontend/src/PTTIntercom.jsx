// frontend/src/PTTIntercom.jsx
import React, { useState, useRef } from "react";
import {
  Room,
  RoomEvent,
  createLocalAudioTrack,
  ExternalE2EEKeyProvider,
} from "livekit-client";
import { apiClient } from "./services/apiClient";
import { useRoomStatus } from "./hooks/useRoomStatus";
import { useSpacebarPTT } from "./hooks/useSpacebarPTT";
import Header from "./components/Header/Header";
import EmergencyBanner from "./components/Banners/EmergencyBanner";
import BroadcastBanner from "./components/Banners/BroadcastBanner";
import RoomGrid from "./components/RoomGrid/RoomGrid";
import Workstation from "./components/Workstation/Workstation";
import Footer from "./components/Footer/Footer";

export default function PTTIntercom() {
  const { rooms, systemStats, refreshStatus } = useRoomStatus(4000);

  const [selectedRoom, setSelectedRoom] = useState(null);
  const [connStatus, setConnStatus] = useState("disconnected");
  const [isTransmitting, setIsTransmitting] = useState(false);
  const [pttMode, setPttMode] = useState("hold");
  const [isMicLocked, setIsMicLocked] = useState(false);
  const [isSpeakerMuted, setIsSpeakerMuted] = useState(false);
  const [speakerVolume, setSpeakerVolume] = useState(1.0);
  const [isBroadcasting, setIsBroadcasting] = useState(false);
  const [isEmergency, setIsEmergency] = useState(false);
  const [patientSpeaking, setPatientSpeaking] = useState(false);
  const [error, setError] = useState(null);

  const roomRef = useRef(null);
  const audioTrackRef = useRef(null);
  const patientAudioRef = useRef(null);
  const broadcastRoomsRef = useRef([]);
  const isConnectingRef = useRef(false);
  const e2eeWorkerRef = useRef(null);

  const createSecureRoom = async (options, e2eeEnabled, e2eeKey) => {
    if (!e2eeEnabled || !e2eeKey) return new Room(options);
    const keyProvider = new ExternalE2EEKeyProvider();
    await keyProvider.setKey(e2eeKey);
    const worker = new Worker(new URL("livekit-client/e2ee-worker", import.meta.url));
    return { room: new Room({ ...options, e2ee: { keyProvider, worker } }), worker };
  };

  // ── Push-to-Talk Logic ──────────────────────────────────────────────
  const startTalking = async () => {
    if (isMicLocked) return;
    if (connStatus !== "connected" && !isBroadcasting && !isEmergency) return;

    if (audioTrackRef.current && !isBroadcasting) {
      try {
        await audioTrackRef.current.unmute();
        if (patientAudioRef.current) {
          patientAudioRef.current.muted = true;
        }
        setIsTransmitting(true);
      } catch (err) {
        console.error("Failed to unmute:", err);
      }
    }
  };

  const stopTalking = async () => {
    if (audioTrackRef.current && !isBroadcasting) {
      try {
        await audioTrackRef.current.mute();
        if (patientAudioRef.current) {
          patientAudioRef.current.muted = isSpeakerMuted;
        }
        setIsTransmitting(false);
      } catch (err) {
        console.error("Failed to mute:", err);
      }
    }
  };

  // ── Spacebar Hotkey Hook ────────────────────────────────────────────
  useSpacebarPTT({
    enabled: connStatus === "connected" || isBroadcasting,
    pttMode,
    isTransmitting,
    onStartTalking: startTalking,
    onStopTalking: stopTalking,
  });

  // ── Room Connection ─────────────────────────────────────────────────
  const handleRoomSelect = async (room) => {
    if (selectedRoom?.name === room.name && connStatus === "connected") return;
    await disconnectCurrentRoom();
    setSelectedRoom(room);
    setError(null);
    await connectToRoom(room.name);
  };

  const disconnectCurrentRoom = async () => {
    if (roomRef.current) {
      try {
        if (audioTrackRef.current) audioTrackRef.current.stop();
        await roomRef.current.disconnect();
      } catch (e) {
        console.warn("Disconnect error:", e);
      }
      roomRef.current = null;
      audioTrackRef.current = null;
    }
    if (e2eeWorkerRef.current) {
      e2eeWorkerRef.current.terminate();
      e2eeWorkerRef.current = null;
    }
    setConnStatus("disconnected");
    setIsTransmitting(false);
    setPatientSpeaking(false);
    isConnectingRef.current = false;
  };

  const connectToRoom = async (roomName) => {
    if (isConnectingRef.current) return;
    isConnectingRef.current = true;
    setConnStatus("connecting");
    setError(null);

    try {
      const { token, livekit_url, ice_servers, e2ee_enabled, e2ee_key } = await apiClient.fetchToken(roomName);

      const secureRoom = await createSecureRoom({
        adaptiveStream: true,
        dynacast: true,
        audioCaptureDefaults: {
          echoCancellation: true,
          noiseSuppression: true,
          autoGainControl: true,
        },
        rtcConfig: ice_servers ? { iceServers: ice_servers } : undefined,
      }, e2ee_enabled, e2ee_key);
      const room = secureRoom.room || secureRoom;
      e2eeWorkerRef.current = secureRoom.worker || null;

      roomRef.current = room;

      room.on(RoomEvent.Connected, () => {
        setConnStatus("connected");
        setError(null);
        refreshStatus();
      });

      room.on(RoomEvent.Disconnected, () => {
        setConnStatus("disconnected");
        setIsTransmitting(false);
        setPatientSpeaking(false);
        isConnectingRef.current = false;
        refreshStatus();
      });

      room.on(RoomEvent.TrackSubscribed, (track) => {
        if (track.kind === "audio") {
          if (patientAudioRef.current) {
            track.attach(patientAudioRef.current);
            patientAudioRef.current.volume = isSpeakerMuted ? 0 : speakerVolume;
            patientAudioRef.current.play().catch(console.warn);
          }
        }
      });

      room.on(RoomEvent.TrackUnsubscribed, (track) => {
        if (track.kind === "audio" && patientAudioRef.current) {
          track.detach(patientAudioRef.current);
          setPatientSpeaking(false);
        }
      });

      room.on(RoomEvent.ActiveSpeakersChanged, (speakers) => {
        setPatientSpeaking(speakers.some((s) => !s.isLocal));
      });

      room.on(RoomEvent.DataReceived, (payload) => {
        try {
          const msg = JSON.parse(new TextDecoder().decode(payload));
          if (msg.type === "emergency_override") {
            setIsEmergency(true);
            playEmergencyTone();
          } else if (msg.type === "broadcast") {
            setIsBroadcasting(true);
          }
        } catch (e) {}
      });

      await room.connect(livekit_url, token, { autoSubscribe: true });
      if (e2ee_enabled) await room.setE2EEEnabled(true);

      const localAudioTrack = await createLocalAudioTrack({
        echoCancellation: true,
        noiseSuppression: true,
        autoGainControl: true,
      });

      audioTrackRef.current = localAudioTrack;
      await room.localParticipant.publishTrack(localAudioTrack);
      await localAudioTrack.mute();

      isConnectingRef.current = false;
    } catch (err) {
      console.error("Connection failed:", err);
      setError("Connection failed: " + err.message);
      setConnStatus("disconnected");
      isConnectingRef.current = false;
    }
  };

  // ── Broadcast ───────────────────────────────────────────────────────
  const toggleBroadcast = async () => {
    if (isBroadcasting) await stopBroadcast();
    else await startBroadcast();
  };

  const startBroadcast = async () => {
    setIsBroadcasting(true);
    setError(null);
    try {
      await apiClient.broadcastToAll();
      const targetRooms = rooms.length > 0 ? rooms : Array.from({ length: 34 }, (_, i) => ({ name: `room-${i + 1}` }));
      const broadcastTrack = await createLocalAudioTrack({
        echoCancellation: true,
        noiseSuppression: true,
        autoGainControl: true,
      });

      const promises = targetRooms.map(async (r) => {
        try {
          const { token, livekit_url, e2ee_enabled, e2ee_key } = await apiClient.fetchToken(r.name, "technician-broadcast");
          const secureRoom = await createSecureRoom({ adaptiveStream: true }, e2ee_enabled, e2ee_key);
          const lkRoom = secureRoom.room || secureRoom;
          await lkRoom.connect(livekit_url, token, { autoSubscribe: false });
          if (e2ee_enabled) await lkRoom.setE2EEEnabled(true);
          await lkRoom.localParticipant.publishTrack(broadcastTrack);
          return { room: lkRoom, track: broadcastTrack, worker: secureRoom.worker || null };
        } catch (e) {
          return null;
        }
      });

      const results = await Promise.all(promises);
      broadcastRoomsRef.current = results.filter(Boolean);
      await broadcastTrack.unmute();
      setIsTransmitting(true);
    } catch (err) {
      setError("Broadcast failed: " + err.message);
      setIsBroadcasting(false);
      setIsTransmitting(false);
    }
  };

  const stopBroadcast = async () => {
    for (const item of broadcastRoomsRef.current) {
      if (item?.room) {
        try { await item.room.disconnect(); } catch (e) {}
      }
      if (item?.worker) item.worker.terminate();
    }
    broadcastRoomsRef.current = [];
    setIsBroadcasting(false);
    setIsTransmitting(false);
  };

  // ── Emergency Override ──────────────────────────────────────────────
  const toggleEmergency = async () => {
    if (isEmergency) {
      setIsEmergency(false);
      await stopBroadcast();
    } else {
      setIsEmergency(true);
      playEmergencyTone();
      try {
        await apiClient.triggerEmergencyOverride();
        await startBroadcast();
      } catch (err) {
        setError("Emergency override failed: " + err.message);
      }
    }
  };

  const playEmergencyTone = () => {
    try {
      const audioCtx = new (window.AudioContext || window.webkitAudioContext)();
      const osc = audioCtx.createOscillator();
      const gain = audioCtx.createGain();
      osc.type = "sawtooth";
      osc.frequency.setValueAtTime(880, audioCtx.currentTime);
      osc.frequency.exponentialRampToValueAtTime(440, audioCtx.currentTime + 0.3);
      gain.gain.setValueAtTime(0.3, audioCtx.currentTime);
      gain.gain.linearRampToValueAtTime(0.01, audioCtx.currentTime + 0.3);
      osc.connect(gain);
      gain.connect(audioCtx.destination);
      osc.start();
      osc.stop(audioCtx.currentTime + 0.35);
    } catch (e) {}
  };

  const toggleSpeakerMute = () => {
    const next = !isSpeakerMuted;
    setIsSpeakerMuted(next);
    if (patientAudioRef.current) patientAudioRef.current.muted = next;
  };

  const handleVolumeChange = (e) => {
    const vol = parseFloat(e.target.value);
    setSpeakerVolume(vol);
    if (patientAudioRef.current) patientAudioRef.current.volume = vol;
  };

  return (
    <div style={styles.appContainer}>
      <audio ref={patientAudioRef} autoPlay playsInline />

      {isEmergency && <EmergencyBanner onDeactivate={toggleEmergency} />}
      {isBroadcasting && !isEmergency && <BroadcastBanner onStop={stopBroadcast} />}

      <Header
        systemStats={systemStats}
        isBroadcasting={isBroadcasting}
        isEmergency={isEmergency}
        onToggleBroadcast={toggleBroadcast}
        onToggleEmergency={toggleEmergency}
      />

      <div style={styles.mainLayout}>
        <RoomGrid
          rooms={rooms}
          selectedRoom={selectedRoom}
          patientSpeaking={patientSpeaking}
          systemStats={systemStats}
          onSelectRoom={handleRoomSelect}
        />

        <Workstation
          selectedRoom={selectedRoom}
          connStatus={connStatus}
          isTransmitting={isTransmitting}
          patientSpeaking={patientSpeaking}
          isMicLocked={isMicLocked}
          isSpeakerMuted={isSpeakerMuted}
          speakerVolume={speakerVolume}
          pttMode={pttMode}
          rooms={rooms}
          error={error}
          onDisconnectRoom={disconnectCurrentRoom}
          onRetryConnect={() => selectedRoom && connectToRoom(selectedRoom.name)}
          onChangePttMode={setPttMode}
          onStartTalking={startTalking}
          onStopTalking={stopTalking}
          onToggleMicLock={() => setIsMicLocked(!isMicLocked)}
          onToggleSpeakerMute={toggleSpeakerMute}
          onChangeVolume={handleVolumeChange}
          onQuickSelectRoom={handleRoomSelect}
        />
      </div>

      <Footer />
    </div>
  );
}

const styles = {
  appContainer: {
    display: "flex",
    flexDirection: "column",
    height: "100vh",
    backgroundColor: "#090d16",
    color: "#f1f5f9",
    fontFamily: "-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif",
    overflow: "hidden",
  },
  mainLayout: {
    display: "flex",
    flex: 1,
    overflow: "hidden",
  },
};
