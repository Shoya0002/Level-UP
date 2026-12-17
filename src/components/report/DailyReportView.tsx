"use client";

import { useEffect, useRef } from "react";
import { createPortal } from "react-dom";
import { AlertTriangle, Check, X } from "lucide-react";
import type { DailyReport } from "@/lib/game/types";
import { HexBackground } from "@/components/shell/HexBackground";
import { SystemWindow } from "@/components/ui/SystemWindow";
import { playSound } from "@/lib/fx/audio";
import { useGame } from "@/store/game";

const fmtDate = (ms: number) => new Date(ms).toLocaleDateString("en-GB", { weekday: "short", day: "2-digit", month: "short" }).replace(",", "").toUpperCase();
const fmtTime = (ms: number) => new Date(ms).toLocaleTimeString("en-US", { hour: "numeric", minute: "2-digit" }).toUpperCase();
const sign = (n: number) => (n < 0 ? "−" : "+") + Math.abs(n);

/** The Daily Report: a full-screen moment shown first after a day ends. Perfect, partial or failed. */
export function DailyReportView({ report }: { report: DailyReport }) {
  const ack = useGame((s) => s.ackReport);
  const btn = useRef<HTMLButtonElement>(null);
  useEffect(() => {
    btn.current?.focus();
    playSound(report.kind === "failed" ? "drop" : "chime");
  }, [report.kind]);

  const failed = report.kind === "failed";
  const perfect = report.kind === "perfect";
  const head = perfect ? "ALL QUESTS COMPLETED" : failed ? "ALL QUESTS FAILED" : `${report.done} OF ${report.total} COMPLETED`;
  const headColor = perfect ? "var(--success)" : failed ? "var(--danger)" : "var(--text-primary)";
  const lvlDrop = report.after.level < report.before.level;
  const xpColor = report.xpNet < 0 ? "var(--danger)" : report.xpNet > 0 ? "var(--success)" : "var(--text-primary)";
  const lost = report.rows.filter((r) => !r.done).reduce((a, r) => a + r.xp, 0);

  const sameLevel = report.after.level === report.before.level;
  const segB = Math.round((report.before.xp / report.before.need) * 25);
  const segA = Math.round((report.after.xp / report.after.need) * 25);

  let banner: { tone: "w" | "d"; title: string; body: string } | null = null;
  if (failed || lvlDrop) {
    banner = {
      tone: "d",
      title: lvlDrop ? `PENALTY APPLIED  ·  −${lost} XP  ·  LEVEL ${report.before.level} → LEVEL ${report.after.level}` : `PENALTY APPLIED  ·  −${lost} XP`,
      body: lvlDrop ? "Your streak of misses cost a level. Complete today's quests to climb back." : "Complete today's quests to make it back.",
    };
  } else if (!perfect && report.after.level > 1 && report.after.xp < report.dayStake) {
    banner = { tone: "w", title: `LEVEL DOWN RISK  ·  ONLY ${report.after.xp} XP BEFORE LEVEL ${report.after.level - 1}`, body: "Complete today's quests to build a buffer." };
  }

  // portal to <body> so the report sits above the top bar (the page container has its own stacking context)
  if (typeof document === "undefined") return null;
  return createPortal(
    <div className="rp" role="dialog" aria-modal="true" aria-label="Daily report">
      <HexBackground ox={0.5} oy={0.45} />
      <div className="rp__in">
        <div className="rp__win fu">
          <SystemWindow title="DAILY REPORT" right={<span className="cap rp__date">{fmtDate(report.endedAt)}</span>}>
            <div className="rp__body">
              <div className="rp__top">
                <h1 style={{ color: headColor }}>
                  {perfect ? <Check size={28} strokeWidth={2.25} aria-hidden /> : <AlertTriangle size={24} strokeWidth={2} aria-hidden />}
                  {head}
                </h1>
                <span className="cap rp__date">DAY ENDED {fmtDate(report.endedAt)} · {fmtTime(report.endedAt)}</span>
              </div>
              <div className="rp__stats">
                <div className="rp__stat"><div className="cap">Completed</div><b style={{ color: report.done ? "var(--success)" : undefined }}>{report.done} / {report.total}</b></div>
                <div className="rp__stat"><div className="cap">Failed</div><b style={{ color: report.total - report.done ? "var(--danger)" : undefined }}>{report.total - report.done}</b></div>
                <div className="rp__stat"><div className="cap">XP change</div><b style={{ color: xpColor }}>{sign(report.xpNet)}</b></div>
                <div className="rp__stat"><div className="cap">Drachmae</div><b>+{report.drachmae}</b></div>
              </div>
              <div className="rp__xp">
                <div className="cap">
                  <span>XP <b style={{ color: "var(--text-primary)", fontWeight: 600 }}>{report.before.xp} → {report.after.xp}</b> / {report.after.need}</span>
                  <span style={{ color: lvlDrop ? "var(--danger)" : "var(--text-primary)" }}>{lvlDrop ? `LEVEL ${report.before.level} → LEVEL ${report.after.level}` : `LEVEL ${report.after.level}`}</span>
                </div>
                <div className="lu-xp" role="img" aria-label="XP change">
                  {Array.from({ length: 25 }, (_, i) => (
                    <i key={i} className={i < segA ? "on" : sameLevel && i < segB ? "risk" : ""} />
                  ))}
                </div>
              </div>
              <div className="rp__rows">
                {report.rows.map((r, i) => (
                  <div key={i} className={`rp__row${r.done ? "" : " fail"}`}>
                    <span className="lu-quest__rk" style={{ width: 28, height: 28, fontSize: 13 }}>{r.rank}</span>
                    <span className="n">{r.name}</span>
                    {r.done ? <span className="lu-badge lu-badge--success"><Check size={12} strokeWidth={2.5} aria-hidden /> Complete</span> : <span className="lu-badge lu-badge--danger"><X size={12} strokeWidth={2.5} aria-hidden /> Failed</span>}
                    <span className="x" style={{ color: r.done ? "var(--success)" : "var(--danger)" }}>{r.done ? "+" : "−"}{r.xp}</span>
                  </div>
                ))}
              </div>
              {banner && (
                <div className={`rp__banner ${banner.tone}`} role={banner.tone === "d" ? "alert" : "status"}>
                  <div><AlertTriangle size={18} aria-hidden /><span>{banner.title}</span></div>
                  <div>{banner.body}</div>
                </div>
              )}
              <div className="rp__cta"><button ref={btn} type="button" className="lu-btn lu-btn--block" onClick={ack}>Acknowledge</button></div>
            </div>
          </SystemWindow>
        </div>
      </div>
    </div>,
    document.body,
  );
}
