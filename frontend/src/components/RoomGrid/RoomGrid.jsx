// frontend/src/components/RoomGrid/RoomGrid.jsx
import React, { useState } from "react";
import RoomCard from "./RoomCard";

export default function RoomGrid({
  rooms,
  selectedRoom,
  patientSpeaking,
  systemStats,
  onSelectRoom,
}) {
  const [filterText, setFilterText] = useState("");
  const [filterTab, setFilterTab] = useState("all"); // 'all' | 'online' | 'in-call'

  const filteredRooms = rooms.filter((room) => {
    const matchesQuery =
      room.label.toLowerCase().includes(filterText.toLowerCase()) ||
      room.name.toLowerCase().includes(filterText.toLowerCase());

    if (!matchesQuery) return false;
    if (filterTab === "online") return room.online;
    if (filterTab === "in-call") return room.in_call;
    return true;
  });

  return (
    <aside style={styles.sidebar}>
      <div style={styles.sidebarHeader}>
        <div style={styles.searchBox}>
          <span style={styles.searchIcon}>🔍</span>
          <input
            type="text"
            placeholder="Search 34 rooms..."
            value={filterText}
            onChange={(e) => setFilterText(e.target.value)}
            style={styles.searchInput}
          />
          {filterText && (
            <button style={styles.clearBtn} onClick={() => setFilterText("")}>
              ×
            </button>
          )}
        </div>

        <div style={styles.tabsRow}>
          <button
            style={{ ...styles.tabBtn, ...(filterTab === "all" ? styles.tabBtnActive : {}) }}
            onClick={() => setFilterTab("all")}
          >
            All ({rooms.length || 34})
          </button>
          <button
            style={{ ...styles.tabBtn, ...(filterTab === "online" ? styles.tabBtnActive : {}) }}
            onClick={() => setFilterTab("online")}
          >
            Online ({systemStats.online})
          </button>
          <button
            style={{ ...styles.tabBtn, ...(filterTab === "in-call" ? styles.tabBtnActive : {}) }}
            onClick={() => setFilterTab("in-call")}
          >
            In Call ({systemStats.in_call})
          </button>
        </div>
      </div>

      <div style={styles.roomGrid}>
        {filteredRooms.map((room) => (
          <RoomCard
            key={room.name}
            room={room}
            isSelected={selectedRoom?.name === room.name}
            patientSpeaking={patientSpeaking}
            onSelect={onSelectRoom}
          />
        ))}
      </div>
    </aside>
  );
}

const styles = {
  sidebar: {
    width: "360px",
    minWidth: "320px",
    backgroundColor: "#0b1120",
    borderRight: "1px solid #1e293b",
    display: "flex",
    flexDirection: "column",
  },
  sidebarHeader: {
    padding: "16px",
    borderBottom: "1px solid #1e293b",
    display: "flex",
    flexDirection: "column",
    gap: "10px",
  },
  searchBox: {
    position: "relative",
    display: "flex",
    alignItems: "center",
  },
  searchIcon: {
    position: "absolute",
    left: "10px",
    fontSize: "13px",
    color: "#64748b",
  },
  searchInput: {
    width: "100%",
    backgroundColor: "#1e293b",
    border: "1px solid #334155",
    color: "#f1f5f9",
    padding: "8px 30px 8px 32px",
    borderRadius: "8px",
    fontSize: "13px",
    outline: "none",
  },
  clearBtn: {
    position: "absolute",
    right: "8px",
    background: "none",
    border: "none",
    color: "#94a3b8",
    fontSize: "16px",
    cursor: "pointer",
  },
  tabsRow: { display: "flex", gap: "6px" },
  tabBtn: {
    flex: 1,
    padding: "6px 8px",
    backgroundColor: "#1e293b",
    color: "#94a3b8",
    border: "none",
    borderRadius: "6px",
    fontSize: "12px",
    cursor: "pointer",
  },
  tabBtnActive: {
    backgroundColor: "#2563eb",
    color: "#ffffff",
    fontWeight: 600,
  },
  roomGrid: {
    flex: 1,
    overflowY: "auto",
    padding: "12px",
    display: "grid",
    gridTemplateColumns: "repeat(2, 1fr)",
    gap: "10px",
    alignContent: "start",
  },
};
