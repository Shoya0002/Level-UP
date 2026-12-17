"use client";

import { Volume2, VolumeX } from "lucide-react";
import { unlockAudio } from "@/lib/fx/audio";
import { useGame } from "@/store/game";

export function MuteButton() {
  const muted = useGame((s) => s.muted);
  const setMuted = useGame((s) => s.setMuted);
  return (
    <button
      type="button"
      className="mute tb__mute"
      aria-pressed={muted}
      aria-label={muted ? "Unmute sound" : "Mute sound"}
      onClick={() => {
        unlockAudio();
        setMuted(!muted);
      }}
    >
      {muted ? <VolumeX size={22} strokeWidth={1.75} aria-hidden /> : <Volume2 size={22} strokeWidth={1.75} aria-hidden />}
    </button>
  );
}
