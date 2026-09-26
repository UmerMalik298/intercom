// frontend/src/hooks/useRoomStatus.js
import { useState, useEffect, useCallback } from "react";
import { apiClient } from "../services/apiClient";

export function useRoomStatus(pollIntervalMs = 4000) {
  const [rooms, setRooms] = useState([]);
  const [systemStats, setSystemStats] = useState({ total: 34, online: 0, in_call: 0, offline: 34 });
  const [loading, setLoading] = useState(true);

  const refreshStatus = useCallback(async () => {
    try {
      const data = await apiClient.getRoomsStatus();
      if (data.rooms && data.rooms.length > 0) {
        setRooms(data.rooms);
        if (data.summary) {
          setSystemStats(data.summary);
        }
      }
    } catch (err) {
      console.warn("Could not poll room status:", err);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    refreshStatus();
    const interval = setInterval(refreshStatus, pollIntervalMs);
    return () => clearInterval(interval);
  }, [refreshStatus, pollIntervalMs]);

  return { rooms, systemStats, loading, refreshStatus };
}
