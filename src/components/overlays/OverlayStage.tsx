"use client";

import { useEffect, useMemo, useRef, useSyncExternalStore } from "react";
import { useMedia } from "@/lib/useMedia";
import { LUFX } from "@/lib/fx/engine";
import { fillOverlayHtml, type OverlayParams } from "@/lib/fx/overlay-html";
import { rankBadgeSvg } from "@/components/ui/RankBadge";
import { OVERLAYS } from "./generated";

const PHONE_Q = "(max-width: 767px)";
const REDUCE_Q = "(prefers-reduced-motion: reduce)";

const useViewport = () =>
  useSyncExternalStore(
    (cb) => { window.addEventListener("resize", cb); return () => window.removeEventListener("resize", cb); },
    () => `${window.innerWidth}x${window.innerHeight}`,
    () => "1440x900",
  );

/** One approved Ascension overlay, drawn on a fixed stage that is scaled to fit the window. */
export function OverlayStage({ kind, params, label, onContinue }: { kind: string; params: OverlayParams; label: string; onContinue: () => void }) {
  const phone = useMedia(PHONE_Q);
  const reduce = useMedia(REDUCE_Q);
  const vp = useViewport();
  const def = OVERLAYS[kind]?.[phone ? "phone" : "desktop"];
  const host = useRef<HTMLDivElement>(null);
  const cv = useRef<HTMLCanvasElement>(null);

  const paramsKey = JSON.stringify(params);
  const html = useMemo(
    () => (def ? fillOverlayHtml(def.html, { ...(JSON.parse(paramsKey) as OverlayParams), rm: reduce ? "rm" : "" }, rankBadgeSvg) : ""),
    [def, reduce, paramsKey],
  );

  useEffect(() => {
    if (!def || !cv.current || !host.current) return;
    const stage = host.current.querySelector<HTMLElement>("#stage");
    const fx = LUFX(cv.current, def.w, def.h, def.scene(def.w, def.h, params), { reduced: reduce, stage });
    // The Continue button fades in late; move focus to it once it is visible so Enter / Space work.
    const btn = host.current.querySelector<HTMLElement>("[data-continue]");
    const focusAt = window.setTimeout(() => btn?.focus({ preventScroll: true }), reduce ? 250 : 3200);
    return () => { fx.stop(); window.clearTimeout(focusAt); };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [def, reduce, html]);

  if (!def) return null;
  const [vw, vh] = vp.split("x").map(Number);
  const scale = Math.min(vw / def.w, vh / def.h);

  return (
    <div className="ov ov-stage" role="dialog" aria-modal="true" aria-label={label}>
      <div className="ov__scrim" style={{ background: def.scrim }} />
      <div
        className="ov__fit"
        style={{ width: def.w, height: def.h, transform: `translate(-50%, -50%) scale(${scale})` }}
        onClick={(e) => { if ((e.target as HTMLElement).closest("[data-continue]")) onContinue(); }}
      >
        <div ref={host} style={{ position: "absolute", inset: 0 }} dangerouslySetInnerHTML={{ __html: html }} />
        <canvas ref={cv} style={{ width: def.w, height: def.h }} />
      </div>
    </div>
  );
}
