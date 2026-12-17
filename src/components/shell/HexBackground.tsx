"use client";

import { useEffect, useRef } from "react";
import { startHexBg, type HexBgOptions } from "@/lib/fx/hexbg";

type Props = Partial<Pick<HexBgOptions, "ox" | "oy" | "still" | "boot">>;

/** The live hexagon network behind every screen. Rebuilds on resize; honours reduced motion (one still frame). */
export function HexBackground({ ox = 0.8, oy = 0.25, still = "0", boot = "0" }: Props) {
  const ref = useRef<HTMLCanvasElement>(null);
  useEffect(() => {
    const cv = ref.current;
    if (!cv) return;
    let stop = () => {};
    let timer = 0;
    const mount = () => {
      stop();
      const w = window.innerWidth;
      const h = window.innerHeight;
      stop = startHexBg(cv, { w, h, r: w < 640 ? 34 : 46, ox, oy, still, boot });
    };
    mount();
    const onResize = () => {
      window.clearTimeout(timer);
      timer = window.setTimeout(mount, 200);
    };
    window.addEventListener("resize", onResize);
    return () => {
      window.removeEventListener("resize", onResize);
      window.clearTimeout(timer);
      stop();
    };
  }, [ox, oy, still, boot]);
  return (
    <div className="shell-bg" aria-hidden="true">
      <canvas ref={ref} />
    </div>
  );
}
