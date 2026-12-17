"use client";

import dynamic from "next/dynamic";
import { useMedia } from "@/lib/useMedia";
import type { RadarPoint } from "./RadarChart";

// Recharts is only downloaded when Stats opens.
const Canvas = dynamic(() => import("./RadarChart"), { ssr: false, loading: () => <div className="st-radar-wait" aria-hidden="true" /> });

export function DomainRadar({ data, top }: { data: RadarPoint[]; top: number }) {
  const reduce = useMedia("(prefers-reduced-motion: reduce)");
  if (data.length < 3) return <div className="st-none">A radar needs at least three domains. Add more in Profile.</div>;
  return (
    <div className="st-radar-box" role="img" aria-label={`Domain radar. ${data.map((d) => `${d.name} ${d.level} of 100`).join(", ")}.`}>
      <Canvas data={data} top={top} animate={!reduce} />
    </div>
  );
}
