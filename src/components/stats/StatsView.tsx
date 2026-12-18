"use client";

import { useMemo, useState } from "react";
import { ArrowDown, ArrowUp, ChevronRight } from "lucide-react";
import { RankBadge } from "@/components/ui/RankBadge";
import { SystemWindow } from "@/components/ui/SystemWindow";
import { XpBar } from "@/components/ui/XpBar";
import { dateKey, dayStatus, type DayStatus } from "@/lib/game/history";
import { overallProgress } from "@/lib/game/levels";
import { rankForLevel, rankTitle } from "@/lib/game/ranks";
import { MAX_LEVEL, RANK_ORDER, specialXpFor, xpToNextLevel, type RankId } from "@/lib/game/rules";
import type { GameState, SpecialQuest } from "@/lib/game/types";
import { useNow } from "@/lib/useNow";
import { useGame } from "@/store/game";
import { fmtDay, fmtDayLabel, fmtWhen } from "./format";
import { DomainRadar } from "./Radar";
import { DaySheet, DomainSheet } from "./Sheets";

/** XP earned over the whole game so far: every finished level plus the progress inside the current one (placeholder maths). */
const totalXp = (g: GameState): number => {
  const o = overallProgress(g.domains);
  let t = o.xp;
  for (let l = 1; l < o.level; l++) t += xpToNextLevel(l);
  return t;
};

function Master({ game }: { game: GameState }) {
  const o = overallProgress(game.domains);
  const rank = rankForLevel(o.level);
  const maxed = o.level >= MAX_LEVEL;
  return (
    <SystemWindow title="MASTER XP" className="st-master">
      <div className="st-master__row">
        <RankBadge rank={rank} size={64} />
        <div>
          <div className="cap">LEVEL</div>
          <div className="st-lv">{o.level}</div>
        </div>
        <div className="st-master__bar">
          <div className="cap st-master__top"><b>{rankTitle(rank).toUpperCase()}</b><span>TOTAL XP <b>{totalXp(game).toLocaleString("en-US")}</b></span></div>
          <XpBar xp={maxed ? o.need : o.xp} max={o.need} label={maxed ? "XP maxed" : `XP ${o.xp} of ${o.need}`} />
          <div className="lu-xp__meta"><span><b>{maxed ? "MAX" : `${o.xp} / ${o.need}`}</b> XP</span><span>{maxed ? "MAX LEVEL" : `${o.need - o.xp} TO LEVEL ${o.level + 1}`}</span></div>
        </div>
      </div>
    </SystemWindow>
  );
}

function RadarCard({ game, fresh }: { game: GameState; fresh: boolean }) {
  const data = game.domains.map((d) => ({ name: d.name, level: d.level }));
  const top = Math.max(25, Math.ceil(Math.max(1, ...data.map((d) => d.level)) / 25) * 25);
  const sorted = [...game.domains].sort((a, b) => b.level - a.level);
  return (
    <SystemWindow title="DOMAIN RADAR">
      <DomainRadar data={data} top={top} />
      <div className="cap st-center">OUTER RING = LEVEL {top} · HOVER A POINT FOR ITS LEVEL</div>
      {fresh || sorted.length === 0 ? (
        <div className="cap st-center" style={{ marginTop: 14 }}>NO DATA YET. COMPLETE QUESTS TO GROW YOUR DOMAINS.</div>
      ) : (
        <div className="cap st-sw"><span>STRONGEST <b>{sorted[0].name.toUpperCase()}</b></span><span>WEAKEST <b style={{ color: "var(--warning)" }}>{sorted[sorted.length - 1].name.toUpperCase()}</b></span></div>
      )}
    </SystemWindow>
  );
}

function Domains({ game, onOpen }: { game: GameState; onOpen: (id: string) => void }) {
  return (
    <SystemWindow title="DOMAIN LEVELS">
      <div>
        {game.domains.map((d) => (
          <button type="button" key={d.id} className="st-dm" onClick={() => onOpen(d.id)}>
            <span className="st-dm__nm">{d.name.toUpperCase()}</span>
            <span className="cap">LEVEL {d.level}</span>
            <span className="st-dm__bar"><XpBar xp={d.xp} max={xpToNextLevel(d.level)} label="Domain XP" /></span>
            <span className="cap st-dm__xt">{Math.round((d.xp / xpToNextLevel(d.level)) * 25)} / 25 XP</span>
            <ChevronRight size={20} aria-hidden style={{ color: "var(--text-muted)", flex: "none" }} /><span className="sr">Open details</span>
          </button>
        ))}
      </div>
      <div className="cap" style={{ letterSpacing: ".14em", paddingTop: 4 }}>TAP A DOMAIN FOR ITS DETAILS</div>
    </SystemWindow>
  );
}

interface Cell { date: Date; st: DayStatus; future: boolean; today: boolean }

function Grid({ game, now, fresh, picked, onOpen }: { game: GameState; now: number; fresh: boolean; picked: string; onOpen: (c: Cell) => void }) {
  const cells = useMemo(() => {
    const today = new Date(now);
    today.setHours(12, 0, 0, 0);
    const byDate = new Map(game.days.map((r) => [r.date, r]));
    const start = new Date(today);
    start.setDate(today.getDate() - (12 * 7 + today.getDay()));
    const out: Cell[] = [];
    for (let j = 0; j < 91; j++) {
      const d = new Date(start);
      d.setDate(start.getDate() + j);
      const key = dateKey(d.getTime());
      out.push({ date: d, st: dayStatus(byDate.get(key)), future: d.getTime() > today.getTime() + 6 * 3600_000, today: key === dateKey(today.getTime()) });
    }
    return out;
  }, [game.days, now]);
  const word: Record<DayStatus, string> = { ok: "all quests done", part: "some quests done", fail: "quests failed", none: "no data" };
  return (
    <SystemWindow title="CONSISTENCY · LAST 90 DAYS">
      <div className="st-gridwrap">
        <div className="st-gdays" aria-hidden="true"><span /><span>MON</span><span /><span>WED</span><span /><span>FRI</span><span /></div>
        <div className="st-gcol">
          {cells.map((c, i) => {
            const k = dateKey(c.date.getTime());
            return (
              <button key={i} type="button" className={`st-gc ${c.future ? "fut" : c.st}${c.today ? " today" : ""}${picked === k ? " sel" : ""}`} aria-hidden={c.future || undefined} tabIndex={c.future ? -1 : 0}
                aria-label={`${fmtDayLabel(c.date)}: ${c.today ? "today, in progress" : word[c.st]}`} onClick={() => onOpen(c)}><i /></button>
            );
          })}
        </div>
      </div>
      {fresh && <div className="cap" style={{ marginTop: 12, letterSpacing: ".14em" }}>NO DATA YET. EACH DAY YOU COMPLETE QUESTS FILLS A SQUARE.</div>}
      <div className="st-lg">
        <span><i /> NO DATA</span><span><i className="fail" /> FAILED</span><span><i className="part" /> PARTIAL</span><span><i className="ok" /> ALL DONE</span>
      </div>
    </SystemWindow>
  );
}

const RANKS_DESC: RankId[] = [...RANK_ORDER].reverse();

function Log({ game, fresh }: { game: GameState; fresh: boolean }) {
  const [out, setOut] = useState<"All" | "Completed" | "Failed">("All");
  const [rank, setRank] = useState<"All" | RankId>("All");
  const domainName = (id: string) => game.domains.find((d) => d.id === id)?.name ?? "";
  const rows = game.specialQuests
    .filter((q) => q.status === "completed" || q.status === "failed" || q.status === "abandoned")
    .filter((q) => (out === "All" || (out === "Completed") === (q.status === "completed")) && (rank === "All" || q.rank === rank))
    .sort((a, b) => (b.endedAt ?? 0) - (a.endedAt ?? 0));
  const chips = <T extends string>(vals: readonly T[], cur: T, set: (v: T) => void, label: string) => (
    <div className="lu-chips" role="group" aria-label={label}>
      {vals.map((v) => <button key={v} type="button" className="lu-chip st-chip" aria-pressed={cur === v} onClick={() => set(v)}>{v}</button>)}
    </div>
  );
  return (
    <SystemWindow title="SPECIAL QUEST LOG">
      <div className="st-filters">
        <div><span className="cap">OUTCOME</span>{chips(["All", "Completed", "Failed"] as const, out, setOut, "Filter by outcome")}</div>
        <div><span className="cap">RANK</span>{chips(["All", ...RANKS_DESC] as const, rank, setRank, "Filter by rank")}</div>
      </div>
      {rows.length > 0 ? (
        <>
          <ul className="st-lrs" aria-label="Special quest log">{rows.map((q) => <LogRow key={q.id} q={q} domain={domainName(q.domainId)} />)}</ul>
          <div className="cap" style={{ marginTop: 14, letterSpacing: ".14em" }}>THE LOG IS PERMANENT. ENTRIES CAN NOT BE DELETED.</div>
        </>
      ) : (
        <div className="st-none">{fresh ? "No special quests yet. Your integrity log fills as you complete or fail them." : "No quests match these filters."}</div>
      )}
    </SystemWindow>
  );
}

function LogRow({ q, domain }: { q: SpecialQuest; domain: string }) {
  const ok = q.status === "completed";
  const xp = specialXpFor(q.rank, q.durationDays);
  return (
    <li className="st-lr">
      <span className="lu-quest__rk st-rk">{q.rank}</span>
      <div style={{ minWidth: 0 }}>
        <div className="st-lr__t">{q.name}</div>
        <div className="st-lr__m">{domain.toUpperCase()}  ·  {q.acceptedAt && q.endedAt ? `${fmtDay(q.acceptedAt)} – ${fmtDay(q.endedAt)}` : ""}</div>
      </div>
      <span>{ok ? <span className="lu-badge lu-badge--success">Completed</span> : <span className="lu-badge lu-badge--danger">Failed</span>}</span>
      <div className="st-lr__x"><div>{ok ? "+" : "−"}{xp} XP</div><div className="st-lr__m">{ok && q.reward ? `+${q.reward} DR` : ""}</div></div>
    </li>
  );
}

function History({ game, fresh }: { game: GameState; fresh: boolean }) {
  const rows = [...game.rankHistory].sort((a, b) => b.at - a.at);
  return (
    <SystemWindow title="RANK HISTORY">
      {rows.length > 0 ? (
        <ul className="st-hist" aria-label="Rank history">
          {rows.map((h, i) => (
            <li className="st-hr" key={`${h.at}-${i}`}>
              {h.kind === "up"
                ? <span className="lu-badge lu-badge--success"><ArrowUp size={12} strokeWidth={2.5} aria-hidden /> Promoted</span>
                : <span className="lu-badge lu-badge--danger"><ArrowDown size={12} strokeWidth={2.5} aria-hidden /> Demoted</span>}
              <span className="st-hr__ch">{h.from} → {h.to}</span>
              <span className="cap st-hr__t">{rankTitle(h.to).toUpperCase()}</span>
              <span className="cap">{fmtWhen(h.at)}</span>
            </li>
          ))}
        </ul>
      ) : (
        <div className="st-none">{fresh ? "No rank changes yet. You start as a Peasant (E)." : "No rank changes yet."}</div>
      )}
    </SystemWindow>
  );
}

/** Stats tab, layout B (dashboard rows). */
export function StatsView() {
  const game = useGame((s) => s.game);
  const now = useNow(60_000) || game.now;
  const [domain, setDomain] = useState<string | null>(null);
  const [day, setDay] = useState<Cell | null>(null);
  const fresh = game.days.length === 0 && game.xpLog.length === 0;
  return (
    <div className="stx">
      <Master game={game} />
      <div className="st-row st-row--a">
        <RadarCard game={game} fresh={fresh} />
        <Domains game={game} onOpen={setDomain} />
      </div>
      <Grid game={game} now={now} fresh={fresh} picked={day ? dateKey(day.date.getTime()) : ""} onOpen={setDay} />
      <div className="st-row st-row--b">
        <Log game={game} fresh={fresh} />
        <History game={game} fresh={fresh} />
      </div>
      {domain && <DomainSheet game={game} domainId={domain} now={now} onClose={() => setDomain(null)} />}
      {day && <DaySheet game={game} date={day.date} today={day.today} onClose={() => setDay(null)} />}
    </div>
  );
}
