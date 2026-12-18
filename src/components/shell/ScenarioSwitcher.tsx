"use client";

import { USE_API } from "@/lib/data";
import { SCENARIOS } from "@/mocks/scenarios";
import { useGame } from "@/store/game";

/** Dev-only: jump to any mock state, like the preview strips on the canvas. Not rendered in production builds. */
export function ScenarioSwitcher() {
  const scenario = useGame((s) => s.scenario);
  const setScenario = useGame((s) => s.setScenario);
  if (process.env.NODE_ENV === "production" || USE_API) return null;
  return (
    <div className="dev-strip" role="group" aria-label="Preview state (dev only)">
      <span className="dev-strip__label">PREVIEW STATE</span>
      {SCENARIOS.map((s) => (
        <button key={s.id} type="button" className={`dev-strip__btn${scenario === s.id ? " on" : ""}`} aria-pressed={scenario === s.id} onClick={() => void setScenario(s.id)}>
          {s.label}
        </button>
      ))}
    </div>
  );
}
