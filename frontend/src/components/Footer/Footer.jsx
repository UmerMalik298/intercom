// frontend/src/components/Footer/Footer.jsx
import React from "react";
import { apiClient } from "../../services/apiClient";

export default function Footer() {
  return (
    <footer style={styles.footer}>
      <div style={styles.footerStatus}>
        <span style={styles.footerDot}></span>
        <span>Backend: {apiClient.baseUrl}</span>
        <span style={styles.footerDivider}>|</span>
        <span>DTLS-SRTP: Active</span>
        <span style={styles.footerDivider}>|</span>
        <span>Signaling: WSS / TLS</span>
      </div>

      <div style={styles.footerHotkeys}>
        <span>Hotkey: <code>[SPACEBAR]</code> = Push-to-Talk</span>
      </div>
    </footer>
  );
}

const styles = {
  footer: {
    display: "flex",
    alignItems: "center",
    justifyContent: "space-between",
    padding: "10px 24px",
    backgroundColor: "#070b12",
    borderTop: "1px solid #1e293b",
    fontSize: "12px",
    color: "#64748b",
  },
  footerStatus: { display: "flex", alignItems: "center", gap: "10px" },
  footerDot: { width: "6px", height: "6px", borderRadius: "50%", backgroundColor: "#22c55e" },
  footerDivider: { color: "#334155" },
  footerHotkeys: { color: "#94a3b8" },
};
