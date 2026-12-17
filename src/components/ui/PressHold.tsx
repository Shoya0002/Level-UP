"use client";

import { useEffect, useRef, useState } from "react";
import { playSound } from "@/lib/fx/audio";

export const HOLD_MS = 1200;

/** Press and hold for 1.2 s to confirm. Works with pointer, Space and Enter. Letting go early shakes and resets. */
export function PressHold({ onComplete, name, next = false }: { onComplete: () => void; name: string; next?: boolean }) {
  const [holding, setHolding] = useState(false);
  const [denied, setDenied] = useState(false);
  const timer = useRef(0);
  const deniedTimer = useRef(0);

  const stop = () => {
    window.clearTimeout(timer.current);
    if (holding) {
      setHolding(false);
      setDenied(true);
      window.clearTimeout(deniedTimer.current);
      deniedTimer.current = window.setTimeout(() => setDenied(false), 350);
    }
  };
  const start = () => {
    if (holding) return;
    setDenied(false);
    setHolding(true);
    playSound("tick");
    window.clearTimeout(timer.current);
    timer.current = window.setTimeout(() => {
      setHolding(false);
      onComplete();
    }, HOLD_MS);
  };
  useEffect(() => () => { window.clearTimeout(timer.current); window.clearTimeout(deniedTimer.current); }, []);

  return (
    <button
      type="button"
      className={`lu-hold${holding ? " is-holding" : ""}${next ? " is-next" : ""}${denied ? " is-denied" : ""}`}
      style={{ ["--p" as string]: holding ? "100%" : "0%", touchAction: "none", userSelect: "none", WebkitUserSelect: "none" }}
      aria-label={`Hold to complete ${name}`}
      onPointerDown={(e) => { if (e.button === 0 || e.pointerType !== "mouse") start(); }}
      onPointerUp={stop}
      onPointerLeave={stop}
      onPointerCancel={stop}
      onContextMenu={(e) => e.preventDefault()}
      onKeyDown={(e) => { if ((e.key === " " || e.key === "Enter") && !e.repeat) { e.preventDefault(); start(); } }}
      onKeyUp={(e) => { if (e.key === " " || e.key === "Enter") stop(); }}
      onBlur={stop}
    >
      <span className="lu-hold__fill" />
      <span className="lu-hold__label">{holding ? "KEEP HOLDING…" : "HOLD TO COMPLETE"}</span>
    </button>
  );
}
