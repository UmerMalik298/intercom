// frontend/src/components/Workstation/PTTButton.jsx
import React from "react";

export default function PTTButton({
  connStatus,
  isTransmitting,
  isMicLocked,
  pttMode,
  onChangeMode,
  onStartTalking,
  onStopTalking,
}) {
  return (
    <div style={styles.pttSection}>
      <div style={styles.pttModeSelector}>
        <label style={styles.pttModeLabel}>Mode:</label>
        <button
          style={{
            ...styles.pttModeBtn,
            ...(pttMode === "hold" ? styles.pttModeBtnActive : {}),
          }}
          onClick={() => onChangeMode("hold")}
        >
          Hold to Talk
        </button>
        <button
          style={{
            ...styles.pttModeBtn,
            ...(pttMode === "toggle" ? styles.pttModeBtnActive : {}),
          }}
          onClick={() => onChangeMode("toggle")}
        >
          Toggle to Talk
        </button>
      </div>

      <div style={styles.pttButtonWrapper}>
        <button
          style={{
            ...styles.largePttButton,
            backgroundColor: isTransmitting
              ? "#dc2626"
              : connStatus !== "connected"
              ? "#334155"
              : "#2563eb",
            boxShadow: isTransmitting
              ? "0 0 0 16px rgba(220, 38, 38, 0.25), 0 10px 30px rgba(220, 38, 38, 0.5)"
              : "0 8px 24px rgba(37, 99, 235, 0.35)",
            transform: isTransmitting ? "scale(0.96)" : "scale(1)",
            cursor: connStatus !== "connected" ? "not-allowed" : "pointer",
          }}
          onMouseDown={(e) => {
            e.preventDefault();
            if (pttMode === "hold") onStartTalking();
          }}
          onMouseUp={(e) => {
            e.preventDefault();
            if (pttMode === "hold") onStopTalking();
          }}
          onMouseLeave={() => {
            if (pttMode === "hold") onStopTalking();
          }}
          onTouchStart={(e) => {
            e.preventDefault();
            if (pttMode === "hold") onStartTalking();
          }}
          onTouchEnd={(e) => {
            e.preventDefault();
            if (pttMode === "hold") onStopTalking();
          }}
          onClick={() => {
            if (pttMode === "toggle") {
              if (isTransmitting) onStopTalking();
              else onStartTalking();
            }
          }}
          disabled={connStatus !== "connected" || isMicLocked}
        >
          <div style={styles.pttIcon}>🎙️</div>
          <div style={styles.pttText}>
            {isTransmitting
              ? "TRANSMITTING..."
              : connStatus === "connecting"
              ? "CONNECTING..."
              : connStatus === "disconnected"
              ? "OFFLINE"
              : pttMode === "hold"
              ? "HOLD TO TALK"
              : "CLICK TO TALK"}
          </div>
          <div style={styles.pttHint}>
            {pttMode === "hold"
              ? "Press & Hold or [Spacebar]"
              : "Click to toggle Mic on/off"}
          </div>
        </button>
      </div>

      <div style={styles.intercomGuide}>
        <span>🔊 <strong>Half-Duplex Operation:</strong> When PTT is pressed, technician transmits voice to room. Release PTT to listen to return audio from patient.</span>
      </div>
    </div>
  );
}

const styles = {
  pttSection: {
    display: "flex",
    flexDirection: "column",
    alignItems: "center",
    backgroundColor: "#0d1322",
    border: "1px solid #1e293b",
    borderRadius: "16px",
    padding: "30px 20px",
    gap: "20px",
  },
  pttModeSelector: {
    display: "flex",
    alignItems: "center",
    gap: "8px",
    backgroundColor: "#111827",
    padding: "4px 8px",
    borderRadius: "8px",
    border: "1px solid #1f2937",
  },
  pttModeLabel: { fontSize: "12px", color: "#64748b", marginRight: "4px" },
  pttModeBtn: {
    backgroundColor: "transparent",
    color: "#94a3b8",
    border: "none",
    padding: "4px 10px",
    borderRadius: "6px",
    fontSize: "12px",
    cursor: "pointer",
  },
  pttModeBtnActive: {
    backgroundColor: "#2563eb",
    color: "#ffffff",
    fontWeight: 600,
  },
  pttButtonWrapper: {
    display: "flex",
    justifyContent: "center",
    alignItems: "center",
    padding: "10px",
  },
  largePttButton: {
    width: "240px",
    height: "240px",
    borderRadius: "50%",
    border: "4px solid rgba(255, 255, 255, 0.1)",
    color: "#ffffff",
    display: "flex",
    flexDirection: "column",
    alignItems: "center",
    justifyContent: "center",
    gap: "6px",
    userSelect: "none",
    transition: "transform 0.1s ease, box-shadow 0.15s ease, background-color 0.2s ease",
  },
  pttIcon: { fontSize: "36px" },
  pttText: { fontSize: "18px", fontWeight: 800, letterSpacing: "1px" },
  pttHint: { fontSize: "11px", opacity: 0.8 },
  intercomGuide: {
    fontSize: "12px",
    color: "#64748b",
    textAlign: "center",
    maxWidth: "500px",
    lineHeight: "1.4",
  },
};
