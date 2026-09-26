// frontend/src/components/RoomGrid/RoomCard.jsx
import React from "react";

export default function RoomCard({
  room,
  isSelected,
  patientSpeaking,
  onSelect,
}) {
  const isOnline = room.online;
  const isSpeaking = room.speaking || (isSelected && patientSpeaking);

  return (
    <button
      onClick={() => onSelect(room)}
      style={{
        ...styles.roomCard,
        ...(isSelected ? styles.roomCardSelected : {}),
        ...(isSpeaking ? styles.roomCardSpeaking : {}),
      }}
    >
      <div style={styles.roomCardTop}>
        <span style={styles.roomNumber}>
          {room.label.replace("Room ", "")}
        </span>
        <span
          style={{
            ...styles.statusDot,
            backgroundColor: isSpeaking
              ? "#ef4444"
              : isSelected
              ? "#3b82f6"
              : isOnline
              ? "#22c55e"
              : "#475569",
            boxShadow: isSpeaking
              ? "0 0 8px #ef4444"
              : isOnline
              ? "0 0 6px rgba(34, 197, 94, 0.4)"
              : "none",
          }}
        />
      </div>

      <div style={styles.roomCardLabel}>{room.label}</div>

      <div style={styles.roomCardFooter}>
        <span style={styles.roomStatusText}>
          {isSpeaking
            ? "Speaking"
            : isSelected
            ? "Connected"
            : isOnline
            ? "Online"
            : "Offline"}
        </span>
      </div>
    </button>
  );
}

const styles = {
  roomCard: {
    backgroundColor: "#111827",
    border: "1px solid #1f2937",
    borderRadius: "10px",
    padding: "12px",
    cursor: "pointer",
    display: "flex",
    flexDirection: "column",
    gap: "4px",
    textAlign: "left",
    transition: "all 0.15s ease",
  },
  roomCardSelected: {
    backgroundColor: "#1e293b",
    borderColor: "#3b82f6",
    boxShadow: "0 0 12px rgba(59, 130, 246, 0.3)",
  },
  roomCardSpeaking: {
    borderColor: "#ef4444",
    backgroundColor: "#2b1115",
  },
  roomCardTop: {
    display: "flex",
    alignItems: "center",
    justifyContent: "space-between",
  },
  roomNumber: {
    fontSize: "18px",
    fontWeight: 700,
    color: "#f8fafc",
  },
  statusDot: {
    width: "10px",
    height: "10px",
    borderRadius: "50%",
  },
  roomCardLabel: {
    fontSize: "13px",
    color: "#94a3b8",
  },
  roomCardFooter: {
    marginTop: "4px",
    display: "flex",
    justifyContent: "space-between",
    alignItems: "center",
  },
  roomStatusText: {
    fontSize: "11px",
    color: "#64748b",
    textTransform: "uppercase",
    letterSpacing: "0.5px",
    fontWeight: 600,
  },
};
