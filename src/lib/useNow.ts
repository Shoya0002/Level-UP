"use client";

import { useSyncExternalStore } from "react";

/** The current time, refreshed every `ms` (default 1 s). Stable inside one tick. */
export function useNow(ms = 1000): number {
  return useSyncExternalStore(
    (cb) => {
      const id = window.setInterval(cb, ms);
      return () => window.clearInterval(id);
    },
    () => Math.floor(Date.now() / ms) * ms,
    () => 0,
  );
}

/** "6H 12M" / "42M" / "58S" */
export function formatLeft(ms: number): string {
  const s = Math.max(0, Math.floor(ms / 1000));
  const h = Math.floor(s / 3600);
  const m = Math.floor((s % 3600) / 60);
  if (h > 0) return `${h}H ${String(m).padStart(2, "0")}M`;
  if (m > 0) return `${m}M`;
  return `${s}S`;
}
