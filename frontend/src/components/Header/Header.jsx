// frontend/src/components/Header/Header.jsx
import React from "react";

export default function Header({
  systemStats,
  isBroadcasting,
  isEmergency,
  onToggleBroadcast,
  onToggleEmergency,
}) {
  return (
    <header style={styles.header}>
      <div style={styles.brand}>
        <div style={styles.logoBadge}>MRI</div>
        <div>
          <h1 style={styles.headerTitle}>PTT Intercom Console</h1>
          <div style={styles.headerSubtitle}>
            Technician Control Station • 34 Isolation Rooms
          </div>
        </div>
      </div>

      <div style={styles.headerControls}>
        <button
          style={{
            ...styles.controlBtn,
            ...(isBroadcasting ? styles.controlBtnActiveWarn : {}),
          }}
          onClick={onToggleBroadcast}
          disabled={isEmergency}
          title="Broadcast live audio to all 34 rooms"
        >
          📢 {isBroadcasting ? "Stop Broadcast" : "Broadcast All"}
        </button>

        <button
          style={{
            ...styles.controlBtn,
            ...styles.emergencyBtn,
            ...(isEmergency ? styles.emergencyBtnActive : {}),
          }}
          onClick={onToggleEmergency}
          title="Emergency Priority Override for all rooms"
        >
          🚨 {isEmergency ? "Cancel Emergency" : "Emergency Override"}
        </button>

        <div style={styles.statsPill}>
          <span style={styles.statsDotGreen}></span>
          <span>{systemStats.online} Online</span>
          <span style={styles.divider}>/</span>
          <span>{systemStats.total} Total</span>
        </div>
      </div>
    </header>
  );
}

const styles = {
  header: {
    display: "flex",
    alignItems: "center",
    justifyContent: "space-between",
    padding: "14px 24px",
    backgroundColor: "#0f172a",
    borderBottom: "1px solid #1e293b",
  },
  brand: { display: "flex", alignItems: "center", gap: "12px" },
  logoBadge: {
    backgroundColor: "#2563eb",
    color: "#ffffff",
    fontWeight: 800,
    fontSize: "13px",
    padding: "6px 10px",
    borderRadius: "6px",
    letterSpacing: "1px",
  },
  headerTitle: { margin: 0, fontSize: "18px", fontWeight: 700, color: "#f8fafc" },
  headerSubtitle: { fontSize: "12px", color: "#64748b", marginTop: "2px" },
  headerControls: { display: "flex", alignItems: "center", gap: "12px" },
  controlBtn: {
    display: "flex",
    alignItems: "center",
    gap: "6px",
    backgroundColor: "#1e293b",
    color: "#e2e8f0",
    border: "1px solid #334155",
    padding: "8px 16px",
    borderRadius: "8px",
    fontSize: "13px",
    fontWeight: 600,
    cursor: "pointer",
    transition: "all 0.15s ease",
  },
  controlBtnActiveWarn: {
    backgroundColor: "#d97706",
    color: "#ffffff",
    borderColor: "#b45309",
  },
  emergencyBtn: {
    backgroundColor: "#7f1d1d",
    color: "#fecaca",
    borderColor: "#991b1b",
  },
  emergencyBtnActive: {
    backgroundColor: "#dc2626",
    color: "#ffffff",
    borderColor: "#ef4444",
  },
  statsPill: {
    display: "flex",
    alignItems: "center",
    gap: "6px",
    backgroundColor: "#111827",
    padding: "6px 12px",
    borderRadius: "20px",
    border: "1px solid #1f2937",
    fontSize: "12px",
    color: "#9ca3af",
  },
  statsDotGreen: {
    width: "8px",
    height: "8px",
    borderRadius: "50%",
    backgroundColor: "#22c55e",
  },
  divider: { color: "#374151" },
};
