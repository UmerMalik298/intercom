// frontend/src/components/Workstation/AudioMeters.jsx
import React from "react";

export default function AudioMeters({ patientSpeaking, isTransmitting }) {
  return (
    <div style={styles.audioMonitorRow}>
      {/* Patient RX Indicator */}
      <div
        style={{
          ...styles.monitorBox,
          borderColor: patientSpeaking ? "#22c55e" : "#1e293b",
          backgroundColor: patientSpeaking ? "#064e3b22" : "#0f172a",
        }}
      >
        <div style={styles.monitorLabel}>PATIENT RETURN AUDIO (RX)</div>
        <div style={styles.speakerIndicator}>
          <span
            style={{
              ...styles.pulseDot,
              backgroundColor: patientSpeaking ? "#22c55e" : "#475569",
              animation: patientSpeaking ? "pulse 0.8s infinite" : "none",
            }}
          />
          <span style={{ fontWeight: 600, color: patientSpeaking ? "#4ade80" : "#94a3b8" }}>
            {patientSpeaking ? "Patient Speaking..." : "Patient Listening"}
          </span>
        </div>
        <div style={styles.vuMeter}>
          <div
            style={{
              ...styles.vuBar,
              width: patientSpeaking ? "85%" : "0%",
              backgroundColor: "#22c55e",
            }}
          />
        </div>
      </div>

      {/* Technician TX Indicator */}
      <div
        style={{
          ...styles.monitorBox,
          borderColor: isTransmitting ? "#ef4444" : "#1e293b",
          backgroundColor: isTransmitting ? "#7f1d1d22" : "#0f172a",
        }}
      >
        <div style={styles.monitorLabel}>TECHNICIAN MIC OUTPUT (TX)</div>
        <div style={styles.speakerIndicator}>
          <span
            style={{
              ...styles.pulseDot,
              backgroundColor: isTransmitting ? "#ef4444" : "#475569",
              animation: isTransmitting ? "pulse 0.8s infinite" : "none",
            }}
          />
          <span style={{ fontWeight: 600, color: isTransmitting ? "#f87171" : "#94a3b8" }}>
            {isTransmitting ? "Transmitting (Mic Open)" : "Muted (Listening)"}
          </span>
        </div>
        <div style={styles.vuMeter}>
          <div
            style={{
              ...styles.vuBar,
              width: isTransmitting ? "92%" : "0%",
              backgroundColor: "#ef4444",
            }}
          />
        </div>
      </div>
    </div>
  );
}

const styles = {
  audioMonitorRow: {
    display: "grid",
    gridTemplateColumns: "1fr 1fr",
    gap: "16px",
  },
  monitorBox: {
    border: "1px solid #1e293b",
    borderRadius: "10px",
    padding: "14px",
    display: "flex",
    flexDirection: "column",
    gap: "8px",
    transition: "all 0.2s ease",
  },
  monitorLabel: {
    fontSize: "11px",
    color: "#64748b",
    fontWeight: 700,
    letterSpacing: "0.5px",
  },
  speakerIndicator: {
    display: "flex",
    alignItems: "center",
    gap: "10px",
    fontSize: "14px",
  },
  pulseDot: {
    width: "10px",
    height: "10px",
    borderRadius: "50%",
  },
  vuMeter: {
    width: "100%",
    height: "6px",
    backgroundColor: "#1e293b",
    borderRadius: "3px",
    overflow: "hidden",
    marginTop: "4px",
  },
  vuBar: {
    height: "100%",
    borderRadius: "3px",
    transition: "width 0.15s ease",
  },
};
