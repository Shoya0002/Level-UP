"use client";

import { ArrowUp } from "lucide-react";
import { Sheet } from "@/components/ui/Layer";
import { dayStatus, summariseDay, summariseDomain, type DayStatus } from "@/lib/game/history";
import { suggestionsFor } from "@/lib/game/suggest";
import type { DayRecord, GameState } from "@/lib/game/types";
import { fmtAgo, fmtDayLabel, signed } from "./format";

const LABEL: Record<DayStatus, string> = { ok: "ALL QUESTS COMPLETED", part: "PARTIAL DAY", fail: "ALL QUESTS FAILED", none: "NO DATA" };
const BADGE: Record<DayStatus, string> = { ok: "lu-badge--success", part: "lu-badge--warning", fail: "lu-badge--danger", none: "lu-badge--neutral" };

export function DomainSheet({ game, domainId, now, onClose }: { game: GameState; domainId: string; now: number; onClose: () => void }) {
  const d = game.domains.find((x) => x.id === domainId);
  if (!d) return null;
  const s = summariseDomain(game, domainId, now);
  const mn = Math.min(...s.series);
  const mx = Math.max(...s.series);
  const line = s.series.map((v, i) => `${(10 + i * (300 / 29)).toFixed(1)},${(70 - (mx === mn ? 35 : ((v - mn) / (mx - mn)) * 56)).toFixed(1)}`).join(" ");
  const tips = suggestionsFor(game, domainId, now);
  return (
    <Sheet title={d.name.toUpperCase()} labelId="ds-title" onClose={onClose}>
      <div className="st-sh-lv"><span className="cap">DOMAIN LEVEL</span><b>{d.level}</b></div>
      <div className="cap st-sh-t">LEVEL OVER THE LAST 30 DAYS</div>
      <svg viewBox="0 0 320 80" width="100%" height="80" role="img" aria-label="Level progression over 30 days" style={{ marginTop: 8 }}>
        <line x1="10" y1="72" x2="310" y2="72" stroke="#1B3556" />
        <polyline points={line} fill="none" stroke="#00D9FF" strokeWidth="2" strokeLinejoin="round" />
      </svg>
      <div className="st-fx-list">
        <div className="st-fx"><span className="cap">XP GAINED · 30 DAYS</span><b style={{ color: "var(--success)" }}>{s.gained.toLocaleString("en-US")}</b></div>
        <div className="st-fx"><span className="cap">XP LOST · 30 DAYS</span><b style={{ color: "var(--danger)" }}>{s.lost.toLocaleString("en-US")}</b></div>
      </div>
      <div className="cap st-sh-t">QUESTS COMPLETED</div>
      {s.recent.length > 0 ? (
        <div className="st-fx-list" style={{ borderTop: 0 }}>
          {s.recent.map((e, i) => (
            <div className="st-fx st-fx--tall" key={`${e.at}-${i}`}>
              <div><div className="st-qn">{e.name}</div><div className="cap st-ago">{fmtAgo(e.at, now)}</div></div>
              <b style={{ fontSize: 14, color: "var(--success)" }}>{signed(e.amount)}</b>
            </div>
          ))}
        </div>
      ) : <div className="st-none" style={{ marginTop: 8 }}>No quests completed in this domain yet.</div>}
      <div className="cap st-sh-t">SYSTEM SUGGESTS</div>
      <div style={{ marginTop: 8 }}>
        {tips.map((t) => (
          <div className="st-sug" key={t}><ArrowUp size={18} aria-hidden /><span>{t}</span></div>
        ))}
      </div>
    </Sheet>
  );
}

export function DaySheet({ game, date, today, onClose }: { game: GameState; date: Date; today: boolean; onClose: () => void }) {
  const key = `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, "0")}-${String(date.getDate()).padStart(2, "0")}`;
  const rec: DayRecord | undefined = game.days.find((r) => r.date === key);
  const st = dayStatus(rec);
  const sum = rec ? summariseDay(rec) : null;
  return (
    <Sheet title={fmtDayLabel(date).toUpperCase()} labelId="dy-title" onClose={onClose}>
      <span className={`lu-badge ${BADGE[st]}`}>{LABEL[st]}</span>
      {rec && sum ? (
        <>
          <div className="st-fx-list" style={{ marginTop: 20 }}>
            <div className="st-fx"><span className="cap">COMPLETED</span><b>{sum.completed}</b></div>
            <div className="st-fx"><span className="cap">FAILED</span><b>{sum.failed}</b></div>
            <div className="st-fx"><span className="cap">XP CHANGE</span><b>{signed(sum.net)}</b></div>
            <div className="st-fx"><span className="cap">PENALTIES</span><b style={{ color: "var(--danger)" }}>{sum.penalty > 0 ? signed(-sum.penalty) : "None"}</b></div>
          </div>
          <div className="cap st-sh-t">DAILY QUESTS</div>
          <div style={{ marginTop: 8 }}>
            {rec.quests.map((q, i) => (
              <div className="st-fx st-fx--row" key={`${q.name}-${i}`}>
                <span className="st-qn">{q.name}</span>
                <b style={{ fontSize: 14, color: q.done ? "var(--success)" : "var(--danger)" }}>{q.done ? "+" : "−"}{q.xp} XP</b>
              </div>
            ))}
          </div>
          <p className="cap st-ro">READ ONLY. THIS DAY CAN NOT BE CHANGED.</p>
        </>
      ) : (
        <p className="st-none-p">{today ? "Today is still in progress. It is added to your history when the day ends." : "No quests were assigned on this day, so there is nothing to show."}</p>
      )}
    </Sheet>
  );
}

