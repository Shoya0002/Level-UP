"use client";

import { PolarAngleAxis, PolarGrid, PolarRadiusAxis, Radar, RadarChart, ResponsiveContainer, Tooltip } from "recharts";

export interface RadarPoint { name: string; level: number }

function Tip({ active, payload }: { active?: boolean; payload?: { payload: RadarPoint }[] }) {
  if (!active || !payload?.length) return null;
  const p = payload[0].payload;
  return <div className="st-tip">{p.name} — {p.level} / 100</div>;
}

/** The domain radar. Loaded only on the Stats page (see Radar.tsx). The outer ring is `top`, not always 100, so a young player still sees a shape. */
export default function RadarCanvas({ data, top, animate }: { data: RadarPoint[]; top: number; animate: boolean }) {
  return (
    <ResponsiveContainer width="100%" aspect={400 / 340} minWidth={0}>
      <RadarChart data={data} outerRadius="68%" margin={{ top: 10, right: 10, bottom: 10, left: 10 }}>
        <PolarGrid gridType="polygon" stroke="#1B3556" />
        <PolarAngleAxis dataKey="name" tick={{ fill: "#C5DAF0", fontSize: 11, letterSpacing: "0.12em", fontWeight: 600 }} tickFormatter={(v: string) => v.toUpperCase()} />
        <PolarRadiusAxis domain={[0, top]} tickCount={5} tick={false} axisLine={false} />
        <Tooltip content={<Tip />} cursor={false} isAnimationActive={false} />
        <Radar dataKey="level" stroke="#00D9FF" strokeWidth={2} fill="rgba(0,217,255,.16)" fillOpacity={1} dot={{ r: 5, fill: "#00D9FF", stroke: "#020817", strokeWidth: 2 }} activeDot={{ r: 8, fill: "#00D9FF", stroke: "#020817", strokeWidth: 2 }} isAnimationActive={animate} animationDuration={700} className="st-radar" />
      </RadarChart>
    </ResponsiveContainer>
  );
}
