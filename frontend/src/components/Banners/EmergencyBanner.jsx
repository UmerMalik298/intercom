// frontend/src/components/Banners/EmergencyBanner.jsx
import React from "react";

export default function EmergencyBanner({ onDeactivate }) {
  return (
    <div style={styles.emergencyBanner}>
      <div style={styles.bannerContent}>
        <span style={styles.emergencyPulseIcon}>🚨</span>
        <div>
          <strong style={{ fontSize: "16px" }}>EMERGENCY OVERRIDE ACTIVE</strong>
          <div style={{ fontSize: "12px", opacity: 0.9 }}>
            Transmitting priority audio across all 34 rooms. Patient mics muted.
          </div>
        </div>
      </div>
      <button style={styles.emergencyCancelBtn} onClick={onDeactivate}>
        DEACTIVATE EMERGENCY
      </button>
    </div>
  );
}

const styles = {
  emergencyBanner: {
    backgroundColor: "#b91c1c",
    color: "#ffffff",
    padding: "12px 24px",
    display: "flex",
    alignItems: "center",
    justifyContent: "space-between",
    boxShadow: "0 4px 20px rgba(185, 28, 28, 0.6)",
    zIndex: 100,
  },
  bannerContent: { display: "flex", alignItems: "center", gap: "14px" },
  emergencyPulseIcon: { fontSize: "24px" },
  emergencyCancelBtn: {
    backgroundColor: "#ffffff",
    color: "#b91c1c",
    fontWeight: "bold",
    border: "none",
    padding: "8px 18px",
    borderRadius: "6px",
    cursor: "pointer",
    fontSize: "13px",
  },
};
