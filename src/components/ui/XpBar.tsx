/** 25-segment XP bar. `riskSegs` marks the last lit segments as at risk (amber) or about to cost a level (red). */
export function XpBar({ xp, max, tone = "none", riskSegs = 0, label }: { xp: number; max: number; tone?: "none" | "amber" | "red"; riskSegs?: number; label?: string }) {
  const lit = max > 0 ? Math.round((xp / max) * 25) : 25;
  const rs = tone === "none" ? 0 : Math.min(lit, riskSegs);
  return (
    <div className="lu-xp" role="img" aria-label={label ?? `XP ${xp} of ${max}`}>
      {Array.from({ length: 25 }, (_, i) => {
        const on = i < lit;
        const risk = on && rs > 0 && i >= lit - rs;
        return <i key={i} className={on ? (risk ? (tone === "red" ? "risk" : "warn") : "on") : ""} />;
      })}
    </div>
  );
}
