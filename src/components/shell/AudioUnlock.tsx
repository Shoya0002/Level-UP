"use client";

import { useEffect } from "react";
import { unlockAudio } from "@/lib/fx/audio";

/** Browsers block sound until the first click, tap or key press. This unlocks it once, silently. */
export function AudioUnlock() {
  useEffect(() => {
    const go = () => {
      unlockAudio();
      window.removeEventListener("pointerdown", go);
      window.removeEventListener("keydown", go);
    };
    window.addEventListener("pointerdown", go);
    window.addEventListener("keydown", go);
    return () => {
      window.removeEventListener("pointerdown", go);
      window.removeEventListener("keydown", go);
    };
  }, []);
  return null;
}
