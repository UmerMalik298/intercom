// frontend/src/hooks/useSpacebarPTT.js
import { useEffect, useRef } from "react";

export function useSpacebarPTT({
  enabled = true,
  pttMode = "hold",
  isTransmitting = false,
  onStartTalking,
  onStopTalking,
}) {
  const isSpacePressedRef = useRef(false);

  useEffect(() => {
    if (!enabled) return;

    const handleKeyDown = (e) => {
      if (e.target.tagName === "INPUT" || e.target.tagName === "TEXTAREA") return;
      if (e.code === "Space" && !isSpacePressedRef.current) {
        e.preventDefault();
        isSpacePressedRef.current = true;
        if (pttMode === "hold") {
          onStartTalking?.();
        } else {
          if (isTransmitting) onStopTalking?.();
          else onStartTalking?.();
        }
      }
    };

    const handleKeyUp = (e) => {
      if (e.target.tagName === "INPUT" || e.target.tagName === "TEXTAREA") return;
      if (e.code === "Space") {
        e.preventDefault();
        isSpacePressedRef.current = false;
        if (pttMode === "hold") {
          onStopTalking?.();
        }
      }
    };

    window.addEventListener("keydown", handleKeyDown);
    window.addEventListener("keyup", handleKeyUp);
    return () => {
      window.removeEventListener("keydown", handleKeyDown);
      window.removeEventListener("keyup", handleKeyUp);
    };
  }, [enabled, pttMode, isTransmitting, onStartTalking, onStopTalking]);
}
