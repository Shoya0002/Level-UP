"use client";

import { useState } from "react";
import { Check, Clock, ScrollText } from "lucide-react";
import { formatLeft } from "@/lib/useNow";
import { useMedia } from "@/lib/useMedia";
import { DAILY_DRACHMAE } from "@/lib/game/rules";
import { dailyXp } from "@/lib/game/quests";
import type { DailyQuest, GameState } from "@/lib/game/types";
import { Sheet } from "@/components/ui/Layer";
import { PressHold } from "@/components/ui/PressHold";
import { SystemWindow } from "@/components/ui/SystemWindow";
import { useGame } from "@/store/game";

const dayEndLabel = (hhmm: string) => {
  const [h, m] = hhmm.split(":").map(Number);
  return `${((h + 11) % 12) + 1}:${String(m).padStart(2, "0")} ${h < 12 ? "AM" : "PM"}`;
};

interface Row { q: DailyQuest; domain: string; xp: number; dr: number; state: "pending" | "done" | "tomorrow" }

export function dailyRows(g: GameState): Row[] {
  return g.dailyQuests.map((q) => ({
    q,
    domain: g.domains.find((d) => d.id === q.domainId)?.name ?? "",
    xp: dailyXp(q),
    dr: DAILY_DRACHMAE[q.rank] ?? 0,
    state: q.startsTomorrow ? "tomorrow" : q.done ? "done" : "pending",
  }));
}

const BADGE = { pending: ["lu-badge--neutral", "Pending"], done: ["lu-badge--success", "Complete"], tomorrow: ["lu-badge--warning", "Starts tomorrow"] } as const;

function Detail({ row, dayEnd }: { row: Row; dayEnd: string }) {
  const [cls, label] = BADGE[row.state];
  const text = row.state === "done"
    ? "Completed today. The reward has been added to your XP and Drachmae."
    : row.state === "tomorrow"
      ? `Starts tomorrow at ${dayEnd}. It can not be completed today and nothing is at stake yet.`
      : "Hold the button for 1.2 seconds to complete it. If the day ends first, the XP shown is deducted.";
  return (
    <div className="qd-detail">
      <div className="qd-detail__head">
        <span className="lu-quest__rk lg">{row.q.rank}</span>
        <div style={{ minWidth: 0 }}>
          <div className="cap">{row.domain.toUpperCase()}</div>
          <h2>{row.q.name}</h2>
        </div>
      </div>
      <span className={`lu-badge ${cls}`}>{label}</span>
      <dl className="qd-facts">
        <div><dt className="cap">REWARD</dt><dd>+{row.xp} XP</dd></div>
        <div><dt className="cap">DRACHMAE</dt><dd>+{row.dr}</dd></div>
        <div><dt className="cap">IF FAILED</dt><dd style={{ color: "var(--danger)", fontSize: 14 }}>{row.state === "tomorrow" ? "NOT AT STAKE YET" : `−${row.xp} XP IF FAILED`}</dd></div>
        <div><dt className="cap">DEADLINE</dt><dd style={{ fontSize: 14 }}>DAY END · {dayEnd}</dd></div>
      </dl>
      <p>{text}</p>
    </div>
  );
}

/** Counts, time left and the New button: sits on the same row as the tabs. */
export function DailyHead({ now, onNew }: { now: number; onNew: () => void }) {
  const game = useGame((s) => s.game);
  const rows = dailyRows(game);
  const pending = rows.filter((r) => r.state === "pending");
  const left = formatLeft(game.dayEndsAt - now);
  return (
    <>
      <span className="cap">{rows.length === 0 ? "NO QUESTS" : `${pending.length} PENDING  ·  ${rows.filter((r) => r.state === "done").length} DONE`}</span>
      <span className="cap qs-time"><Clock size={16} aria-hidden />{pending.length ? `${left} LEFT` : `RESETS IN ${left}`}</span>
      <button type="button" className="lu-btn lu-btn--sm lu-btn--secondary" onClick={onNew}>New daily quest</button>
    </>
  );
}

export function DailyTab({ onNew, picked, setPicked }: { onNew: () => void; picked: string; setPicked: (id: string) => void }) {
  const game = useGame((s) => s.game);
  const complete = useGame((s) => s.complete);
  const [sheet, setSheet] = useState(false);
  const [live, setLive] = useState("");
  const phone = useMedia("(max-width: 1023px)");
  const rows = dailyRows(game);
  const pending = rows.filter((r) => r.state === "pending");
  const nextId = pending[0]?.q.id;
  const selId = rows.some((r) => r.q.id === picked) ? picked : nextId ?? rows[0]?.q.id ?? "";
  const sel = rows.find((r) => r.q.id === selId);
  const dayEnd = dayEndLabel(game.settings.dayEnd);

  return (
    <>
      <div className="qs-grid">
        <SystemWindow title="DAILY QUESTS" className="fu">
          {rows.length === 0 ? (
            <div className="hm-empty">
              <span style={{ color: "var(--border-control)" }}><ScrollText size={44} strokeWidth={1.25} aria-hidden /></span>
              <h3>No daily quests yet</h3>
              <p>Daily quests are the habits you repeat every day. Create your first one to start earning XP. It starts tomorrow.</p>
              <button type="button" className="lu-btn" onClick={onNew}>New daily quest</button>
            </div>
          ) : (
            <>
              <ul className="qd-list">
                {rows.map((r) => (
                  <li key={r.q.id} className={`lu-quest qd${r.state === "done" ? " is-done" : ""}${selId === r.q.id ? " sel" : ""}`}>
                    <button type="button" className="qd__main" aria-pressed={selId === r.q.id} onClick={() => { setPicked(r.q.id); setSheet(true); }}>
                      <span className="lu-quest__rk">{r.q.rank}</span>
                      <span className="qd__txt">
                        <span className="lu-quest__name">{r.q.name}</span>
                        <span className="qd__meta">{r.domain.toUpperCase()}  ·  {BADGE[r.state][1]}</span>
                      </span>
                      <span className="lu-quest__xp">+{r.xp} XP</span>
                    </button>
                    {r.state === "pending" && (
                      <PressHold name={r.q.name} next={r.q.id === nextId} onComplete={() => { setLive(`${r.q.name} complete, plus ${r.xp} XP and ${r.dr} Drachmae`); complete(r.q.id); }} />
                    )}
                    {r.state === "done" && <span className="hm-done qd__done"><Check size={16} strokeWidth={2.5} aria-hidden /> COMPLETE</span>}
                  </li>
                ))}
              </ul>
              <div className="cap qs-foot">DAILY QUESTS CAN NOT BE PAUSED OR DELETED. NEW QUESTS START TOMORROW.</div>
            </>
          )}
        </SystemWindow>
        {!phone && sel && (
          <SystemWindow title="QUEST DETAIL" className="fu qs-detailwin"><Detail row={sel} dayEnd={dayEnd} /></SystemWindow>
        )}
      </div>
      {phone && sheet && sel && (
        <Sheet title="Quest detail" labelId="qd-title" onClose={() => setSheet(false)}><Detail row={sel} dayEnd={dayEnd} /></Sheet>
      )}
      <div className="sr" role="status" aria-live="polite">{live}</div>
    </>
  );
}
