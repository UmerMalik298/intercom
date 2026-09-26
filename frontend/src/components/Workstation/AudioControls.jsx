// frontend/src/components/Workstation/AudioControls.jsx
import React from "react";

export default function AudioControls({
  isMicLocked,
  isSpeakerMuted,
  speakerVolume,
  onToggleMicLock,
  onToggleSpeakerMute,
  onChangeVolume,
}) {
  return (
    <div style={styles.audioControlsRow}>
      {/* Mic Lock / Mute */}
      <button
        style={{
          ...styles.actionToggleBtn,
          ...(isMicLocked ? styles.actionToggleBtnActive : {}),
        }}
        onClick={onToggleMicLock}
        title="Locks microphone in muted state"
      >
        {isMicLocked ? "🔒 Mic Locked Muted" : "🔓 Mic Unlocked"}
      </button>

      {/* Speaker Mute */}
      <button
        style={{
          ...styles.actionToggleBtn,
          ...(isSpeakerMuted ? styles.actionToggleBtnActive : {}),
        }}
        onClick={onToggleSpeakerMute}
        title="Mute incoming audio from room"
      >
        {isSpeakerMuted ? "🔇 Speaker Muted" : "🔊 Speaker Active"}
      </button>

      {/* Speaker Volume Slider */}
      <div style={styles.volumeGroup}>
        <span style={styles.volLabel}>Vol:</span>
        <input
          type="range"
          min="0"
          max="1"
          step="0.05"
          value={speakerVolume}
          onChange={onChangeVolume}
          style={styles.slider}
        />
        <span style={styles.volValue}>{Math.round(speakerVolume * 100)}%</span>
      </div>
    </div>
  );
}

const styles = {
  audioControlsRow: {
    display: "flex",
    alignItems: "center",
    justifyContent: "space-between",
    backgroundColor: "#0d1322",
    border: "1px solid #1e293b",
    borderRadius: "12px",
    padding: "14px 20px",
    flexWrap: "wrap",
    gap: "12px",
  },
  actionToggleBtn: {
    backgroundColor: "#1e293b",
    color: "#e2e8f0",
    border: "1px solid #334155",
    padding: "8px 16px",
    borderRadius: "8px",
    fontSize: "13px",
    fontWeight: 600,
    cursor: "pointer",
  },
  actionToggleBtnActive: {
    backgroundColor: "#450a0a",
    color: "#fca5a5",
    borderColor: "#7f1d1d",
  },
  volumeGroup: {
    display: "flex",
    alignItems: "center",
    gap: "10px",
  },
  volLabel: { fontSize: "12px", color: "#64748b" },
  slider: {
    accentColor: "#2563eb",
    cursor: "pointer",
    width: "100px",
  },
  volValue: { fontSize: "12px", color: "#94a3b8", width: "35px" },
};
