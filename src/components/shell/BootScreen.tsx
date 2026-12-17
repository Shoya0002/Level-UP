"use client";

import { useEffect, useSyncExternalStore } from "react";
import { Volume2, VolumeX } from "lucide-react";
import { getAudioState, playSound, subscribeAudio, unlockAudio } from "@/lib/fx/audio";
import { useGame } from "@/store/game";
import { HexBackground } from "./HexBackground";

const QUERY = "(prefers-reduced-motion: reduce)";
const subscribe = (cb: () => void) => {
  const m = window.matchMedia(QUERY);
  m.addEventListener("change", cb);
  return () => m.removeEventListener("change", cb);
};
const getReduce = (): boolean | null => window.matchMedia(QUERY).matches;
const getServerReduce = (): boolean | null => null;

const DURATION_MS = 5000;
const CALM_MS = 2500;

/** The 5-second boot sequence. Not skippable. Reduced motion shows one calm frame instead. */
export function BootScreen({ onDone }: { onDone: () => void }) {
  const calm = useSyncExternalStore(subscribe, getReduce, getServerReduce);
  const muted = useGame((s) => s.muted);
  const setMuted = useGame((s) => s.setMuted);
  const audio = useSyncExternalStore(subscribeAudio, getAudioState, () => "blocked" as const);

  // Start the audio engine now. If the browser allows sound for this site it runs at once; otherwise it waits for the first click or key.
  useEffect(() => { unlockAudio(); }, []);

  useEffect(() => {
    if (calm === null) return;
    const timers: number[] = [];
    if (calm) {
      timers.push(window.setTimeout(() => playSound("chime"), 300));
      timers.push(window.setTimeout(onDone, CALM_MS));
    } else {
      // tick per log line, rising tone while it loads, chime and impact on SYSTEM ONLINE
      [1.0, 1.6, 2.2].forEach((s) => timers.push(window.setTimeout(() => playSound("tick"), s * 1000)));
      timers.push(window.setTimeout(() => playSound("rise"), 600));
      timers.push(window.setTimeout(() => { playSound("impact"); playSound("chime", 0.1); }, 3800));
      timers.push(window.setTimeout(onDone, DURATION_MS));
    }
    return () => timers.forEach((t) => window.clearTimeout(t));
  }, [calm, onDone]);

  if (calm === null) return <div className="boot" aria-hidden="true" />;
  return (
    <div className={`boot ${calm ? "boot--calm" : "boot--on"}`} role="status" aria-live="polite" aria-label={calm ? "System online" : "System initializing"}>
      <HexBackground still={calm ? "1" : "0"} boot={calm ? "0" : "1"} ox={0.5} oy={0.5} />
      <div className="boot__stack" aria-hidden="true">
        <div className="boot__title">SYSTEM INITIALIZING</div>
        <div className="boot__segs">{Array.from({ length: 12 }, (_, i) => <i key={i} />)}</div>
        <div className="boot__log">
          <div>LOADING PLAYER DATA…</div>
          <div>SYNCING DOMAINS…</div>
          <div>CALIBRATING RANK…</div>
        </div>
      </div>
      <div className="boot__online">SYSTEM ONLINE</div>
      <div className="boot__flash" aria-hidden="true" />
      <div className="boot__dot" aria-hidden="true" />
      <div className="boot__black" aria-hidden="true" />
      {audio === "blocked" && !muted && <div className="boot__hint">CLICK OR PRESS ANY KEY FOR SOUND</div>}
      <button
        type="button"
        className="lu-mute boot__mute"
        aria-pressed={muted}
        aria-label="Mute sound"
        onClick={() => { unlockAudio(); setMuted(!muted); }}
      >
        {muted ? <VolumeX size={22} strokeWidth={1.75} aria-hidden /> : <Volume2 size={22} strokeWidth={1.75} aria-hidden />}
      </button>
    </div>
  );
}
