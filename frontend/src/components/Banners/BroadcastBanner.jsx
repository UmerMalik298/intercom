// frontend/src/components/Banners/BroadcastBanner.jsx
import React from "react";

export default function BroadcastBanner({ onStop }) {
  return (
    <div style={styles.broadcastBanner}>
      <div style={styles.bannerContent}>
        <span style={{ fontSize: "20px" }}>📢</span>
        <div>
          <strong style={{ fontSize: "15px" }}>GLOBAL BROADCAST ACTIVE</strong>
          <div style={{ fontSize: "12px", opacity: 0.9 }}>
            Broadcasting audio live to all 34 rooms simultaneously.
          </div>
        </div>
      </div>
      <button style={styles.broadcastCancelBtn} onClick={onStop}>
        End Broadcast
      </button>
    </div>
  );
}

const styles = {
  broadcastBanner: {
    backgroundColor: "#1e40af",
    color: "#ffffff",
    padding: "12px 24px",
    display: "flex",
    alignItems: "center",
    justifyContent: "space-between",
    boxShadow: "0 4px 20px rgba(30, 64, 175, 0.5)",
    zIndex: 100,
  },
  bannerContent: { display: "flex", alignItems: "center", gap: "14px" },
  broadcastCancelBtn: {
    backgroundColor: "rgba(255, 255, 255, 0.2)",
    color: "#ffffff",
    fontWeight: "bold",
    border: "1px solid rgba(255, 255, 255, 0.4)",
    padding: "8px 18px",
    borderRadius: "6px",
    cursor: "pointer",
    fontSize: "13px",
  },
};
