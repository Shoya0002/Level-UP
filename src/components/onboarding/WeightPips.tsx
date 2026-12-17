"use client";

import { Minus, Plus } from "lucide-react";
import { playSound } from "@/lib/fx/audio";
import { WEIGHT_MAX, WEIGHT_MIN } from "@/lib/game/rules";

const clamp = (n: number) => Math.max(WEIGHT_MIN, Math.min(WEIGHT_MAX, n));

/** Weight 1 to 10 as ten tappable pips (a segmented meter, like the XP bar), plus minus/plus buttons for small screens. */
export function WeightPips({ name, value, onChange }: { name: string; value: number; onChange: (n: number) => void }) {
  const set = (n: number) => { playSound("tick"); onChange(clamp(n)); };
  return (
    <div className="dm-l2">
      <button type="button" className="dm-sb" aria-label={`Decrease weight of ${name}`} disabled={value <= WEIGHT_MIN} onClick={() => set(value - 1)}>
        <Minus size={18} aria-hidden />
      </button>
      <div className="dm-pips" role="radiogroup" aria-label={`Weight of ${name}`}>
        {Array.from({ length: WEIGHT_MAX }, (_, i) => i + 1).map((i) => (
          <button key={i} type="button" role="radio" aria-checked={i === value} aria-label={`Weight ${i}`} className={`dm-pip${i <= value ? " on" : ""}`} onClick={() => set(i)} />
        ))}
      </div>
      <button type="button" className="dm-sb" aria-label={`Increase weight of ${name}`} disabled={value >= WEIGHT_MAX} onClick={() => set(value + 1)}>
        <Plus size={18} aria-hidden />
      </button>
    </div>
  );
}
