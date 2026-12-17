"use client";

import { AlertCircle, Volume2, VolumeX } from "lucide-react";
import { unlockAudio } from "@/lib/fx/audio";
import { useGame } from "@/store/game";

export function OnboardMute() {
  const muted = useGame((s) => s.muted);
  const setMuted = useGame((s) => s.setMuted);
  return (
    <button
      type="button"
      className="lu-mute ob-mute"
      aria-pressed={muted}
      aria-label="Mute sound"
      onClick={() => { unlockAudio(); setMuted(!muted); }}
    >
      {muted ? <VolumeX size={22} strokeWidth={1.75} aria-hidden /> : <Volume2 size={22} strokeWidth={1.75} aria-hidden />}
    </button>
  );
}

export function Steps({ n, title, sub, lead }: { n: 1 | 2 | 3; title: string; sub?: string; lead?: string }) {
  return (
    <>
      <div className="st fu">
        <div className="st__bars" aria-hidden="true">
          {[1, 2, 3].map((i) => <i key={i} className={i <= n ? "on" : ""} />)}
        </div>
        <span className="st__n">STEP {n} / 3</span>
      </div>
      <h1 className="ob__h fu">{title}</h1>
      {sub && <p className="ob__sub fu">{sub}</p>}
      {lead && <p className="ob__lead fu">{lead}</p>}
    </>
  );
}

export function FieldError({ id, children }: { id?: string; children: React.ReactNode }) {
  return (
    <div className="lu-msg" id={id} role="alert">
      <AlertCircle size={14} aria-hidden />
      {children}
    </div>
  );
}
