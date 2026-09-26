// frontend/src/components/Workstation/Workstation.jsx
import React from "react";
import AudioMeters from "./AudioMeters";
import PTTButton from "./PTTButton";
import AudioControls from "./AudioControls";

export default function Workstation({
  selectedRoom,
  connStatus,
  isTransmitting,
  patientSpeaking,
  isMicLocked,
  isSpeakerMuted,
  speakerVolume,
  pttMode,
  rooms,
  error,
  onDisconnectRoom,
  onRetryConnect,
  onChangePttMode,
  onStartTalking,
  onStopTalking,
  onToggleMicLock,
  onToggleSpeakerMute,
  onChangeVolume,
  onQuickSelectRoom,
}) {
  return (
    <section style={styles.workstation}>
      {error && (
        <div style={styles.errorAlert}>
          <span>⚠️ {error}</span>
          <button style={styles.retryBtn} onClick={onRetryConnect}>
            Retry
          </button>
        </div>
      )}

      {selectedRoom ? (
        <div style={styles.activeRoomPanel}>
          {/* Header Info */}
          <div style={styles.activeRoomHeader}>
            <div>
              <div style={styles.roomBadge}>DIRECT ONE-TO-ONE CHANNEL</div>
              <h2 style={styles.activeRoomTitle}>{selectedRoom.label}</h2>
              <div style={styles.activeRoomMeta}>
                <span>Identifier: <code>{selectedRoom.name}</code></span>
                <span style={styles.metaDot}>•</span>
                <span
                  style={{
                    color:
                      connStatus === "connected"
                        ? "#22c55e"
                        : connStatus === "connecting"
                        ? "#f59e0b"
                        : "#94a3b8",
                  }}
                >
                  {connStatus === "connected"
                    ? "● Live Channel Open"
                    : connStatus === "connecting"
                    ? "○ Establishing WebRTC Link..."
                    : "Disconnected"}
                </span>
              </div>
            </div>

            <button style={styles.disconnectBtn} onClick={onDisconnectRoom}>
              ✕ Close Channel
            </button>
          </div>

          {/* Audio VU Meters */}
          <AudioMeters
            patientSpeaking={patientSpeaking}
            isTransmitting={isTransmitting}
          />

          {/* Large PTT Button */}
          <PTTButton
            connStatus={connStatus}
            isTransmitting={isTransmitting}
            isMicLocked={isMicLocked}
            pttMode={pttMode}
            onChangeMode={onChangePttMode}
            onStartTalking={onStartTalking}
            onStopTalking={onStopTalking}
          />

          {/* Audio Controls */}
          <AudioControls
            isMicLocked={isMicLocked}
            isSpeakerMuted={isSpeakerMuted}
            speakerVolume={speakerVolume}
            onToggleMicLock={onToggleMicLock}
            onToggleSpeakerMute={onToggleSpeakerMute}
            onChangeVolume={onChangeVolume}
          />
        </div>
      ) : (
        <div style={styles.emptyState}>
          <div style={styles.emptyIcon}>🚪</div>
          <h3 style={styles.emptyTitle}>Select an Intercom Room</h3>
          <p style={styles.emptyText}>
            Choose any of the 34 available isolation rooms from the left panel to establish a direct half-duplex audio link.
          </p>
          <div style={styles.emptyQuickList}>
            <span>Quick Select:</span>
            {rooms.slice(0, 6).map((r) => (
              <button
                key={r.name}
                style={styles.quickRoomBtn}
                onClick={() => onQuickSelectRoom(r)}
              >
                {r.label}
              </button>
            ))}
          </div>
        </div>
      )}
    </section>
  );
}

const styles = {
  workstation: {
    flex: 1,
    display: "flex",
    flexDirection: "column",
    backgroundColor: "#080c14",
    padding: "24px",
    overflowY: "auto",
  },
  errorAlert: {
    backgroundColor: "#450a0a",
    border: "1px solid #b91c1c",
    color: "#fca5a5",
    padding: "10px 16px",
    borderRadius: "8px",
    fontSize: "13px",
    marginBottom: "16px",
    display: "flex",
    alignItems: "center",
    justifyContent: "space-between",
  },
  retryBtn: {
    backgroundColor: "#7f1d1d",
    color: "#ffffff",
    border: "none",
    padding: "4px 12px",
    borderRadius: "4px",
    cursor: "pointer",
  },
  activeRoomPanel: {
    display: "flex",
    flexDirection: "column",
    gap: "20px",
    maxWidth: "800px",
    margin: "0 auto",
    width: "100%",
  },
  activeRoomHeader: {
    display: "flex",
    justifyContent: "space-between",
    alignItems: "flex-start",
    borderBottom: "1px solid #1e293b",
    paddingBottom: "16px",
  },
  roomBadge: {
    fontSize: "11px",
    color: "#3b82f6",
    fontWeight: 700,
    letterSpacing: "1px",
    marginBottom: "4px",
  },
  activeRoomTitle: {
    margin: 0,
    fontSize: "26px",
    fontWeight: 800,
    color: "#f8fafc",
  },
  activeRoomMeta: {
    display: "flex",
    alignItems: "center",
    gap: "8px",
    fontSize: "13px",
    color: "#94a3b8",
    marginTop: "6px",
  },
  metaDot: { color: "#475569" },
  disconnectBtn: {
    backgroundColor: "transparent",
    color: "#94a3b8",
    border: "1px solid #334155",
    padding: "6px 14px",
    borderRadius: "6px",
    fontSize: "12px",
    cursor: "pointer",
  },
  emptyState: {
    flex: 1,
    display: "flex",
    flexDirection: "column",
    alignItems: "center",
    justifyContent: "center",
    gap: "14px",
    textAlign: "center",
    padding: "40px 20px",
  },
  emptyIcon: { fontSize: "48px", opacity: 0.4 },
  emptyTitle: { margin: 0, fontSize: "20px", fontWeight: 700, color: "#f8fafc" },
  emptyText: {
    margin: 0,
    fontSize: "14px",
    color: "#64748b",
    maxWidth: "460px",
    lineHeight: "1.5",
  },
  emptyQuickList: {
    display: "flex",
    alignItems: "center",
    gap: "8px",
    marginTop: "16px",
    flexWrap: "wrap",
    justifyContent: "center",
    fontSize: "13px",
    color: "#64748b",
  },
  quickRoomBtn: {
    backgroundColor: "#1e293b",
    color: "#93c5fd",
    border: "1px solid #334155",
    borderRadius: "6px",
    padding: "6px 12px",
    fontSize: "12px",
    cursor: "pointer",
  },
};
