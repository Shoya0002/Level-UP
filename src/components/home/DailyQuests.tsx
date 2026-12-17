"use client";

import Link from "next/link";
import { useState } from "react";
import { AlertTriangle, Check, Clock, ScrollText, TriangleAlert } from "lucide-react";
import { formatLeft } from "@/lib/useNow";
import type { Risk } from "@/lib/game/day";
import { activeDailies, dailyXp } from "@/lib/game/quests";
import type { GameState } from "@/lib/game/types";
import { PressHold } from "@/components/ui/PressHold";
import { SystemWindow } from "@/components/ui/SystemWindow";
import { useGame } from "@/store/game";

export function DailyQuests({ game, risk, now }: { game: GameState; risk: Risk; now: number }) {
  const complete = useGame((s) => s.complete);
  const [live, setLive] = useState("");
  const quests = activeDailies(game);
  const pending = quests.filter((q) => !q.done);
  const none = quests.length === 0;
  const cleared = !none && pending.length === 0;
  const left = formatLeft(game.dayEndsAt - now);
  const nextId = pending[0]?.id;
  const head = none ? "[ ! ]  NO DAILY QUESTS YET" : cleared ? "[ OK ]  DAILY QUESTS CLEARED" : "[ ! ]  DAILY QUESTS HAVE ARRIVED";
  const timeLabel = none ? "" : cleared ? `RESETS IN ${left}` : `${left} LEFT  ·  ${pending.length} REMAINING`;
  const toneCls = risk.tone === "none" ? "" : risk.tone;

  return (
    <SystemWindow title="SYSTEM  ·  DAILY QUESTS" hero className="fu" style={{ animationDelay: ".15s", position: "relative" }}>
      <div className="hm-scan" aria-hidden="true" />
      <div className="hm-head">
        <h2>{head}</h2>
        {timeLabel && <span className={`cap hm-time ${toneCls}`}><Clock size={14} aria-hidden />{timeLabel}</span>}
      </div>
      {risk.tone === "amber" && (
        <div className="hm-banner amber" role="status"><TriangleAlert size={16} aria-hidden /><span>XP AT RISK  ·  UP TO −{risk.riskXp} XP IF TODAY IS FAILED</span></div>
      )}
      {risk.tone === "red" && (
        <div className="hm-banner red" role="alert"><AlertTriangle size={16} aria-hidden /><span>LEVEL DOWN RISK  ·  −{risk.riskXp} XP  ·  LEVEL {risk.lowerLevel}</span></div>
      )}
      {none ? (
        <div className="hm-empty">
          <span style={{ color: "var(--border-control)" }}><ScrollText size={44} strokeWidth={1.5} aria-hidden /></span>
          <h3>NO DAILY QUESTS YET</h3>
          <p>Daily quests are the habits you repeat every day. Create your first one to start earning XP.</p>
          <Link href="/quests" className="lu-btn" style={{ marginTop: 8, textDecoration: "none" }}>New daily quest</Link>
        </div>
      ) : (
        <div className="hm-list">
          {quests.map((q) => (
            <div key={q.id} className={`lu-quest${q.done ? " is-done" : ""}`}>
              <span className="lu-quest__rk" aria-label={`Rank ${q.rank}`}>{q.rank}</span>
              <span className="lu-quest__name">{q.name}</span>
              <span className="lu-quest__xp">+{dailyXp(q)} XP</span>
              {q.done ? (
                <span className="hm-done"><Check size={16} strokeWidth={2.5} aria-hidden /> COMPLETE</span>
              ) : (
                <PressHold
                  name={q.name}
                  next={q.id === nextId}
                  onComplete={() => { setLive(`${q.name} complete, plus ${dailyXp(q)} XP`); complete(q.id); }}
                />
              )}
            </div>
          ))}
        </div>
      )}
      {pending.length > 0 && <div className="cap hm-note">FAILURE TO COMPLETE WILL APPLY A PENALTY AT DAY END.</div>}
      <div className="sr" role="status" aria-live="polite">{live}</div>
    </SystemWindow>
  );
}
