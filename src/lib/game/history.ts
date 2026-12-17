import type { GameEvent } from "./events";
import type { Domain, GameState, RankChange, XpEntry } from "./types";

const pad = (n: number) => String(n).padStart(2, "0");

/** Local calendar day of a timestamp, "YYYY-MM-DD". */
export const dateKey = (ms: number): string => {
  const d = new Date(ms);
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
};

/** A "YYYY-MM-DD" key back to a local Date (midnight). */
export const parseDateKey = (key: string): Date => {
  const [y, m, d] = key.split("-").map(Number);
  return new Date(y, m - 1, d);
};

/** Add one XP change to the log. `after` is the domain list once the change has been applied. */
export function logXp(g: GameState, after: Domain[], e: Omit<XpEntry, "levelAfter">): XpEntry[] {
  const level = after.find((d) => d.id === e.domainId)?.level ?? 1;
  return [...g.xpLog, { ...e, levelAfter: level }];
}

/** Add the rank promotions and demotions among `events` to the rank history. */
export function logRanks(g: GameState, events: GameEvent[], at: number): RankChange[] {
  const out = [...g.rankHistory];
  for (const e of events) {
    if (e.type === "rankUp") out.push({ kind: "up", from: e.from, to: e.to, at });
    if (e.type === "rankDown") out.push({ kind: "down", from: e.from, to: e.to, at });
  }
  return out;
}

/** Status of a day for the grid: all done, partial, all failed, or no data. */
export type DayStatus = "ok" | "part" | "fail" | "none";

export function dayStatus(r: { quests: { done: boolean }[] } | undefined): DayStatus {
  if (!r || r.quests.length === 0) return "none";
  const done = r.quests.filter((q) => q.done).length;
  return done === r.quests.length ? "ok" : done === 0 ? "fail" : "part";
}

export interface DaySummary {
  completed: number;
  failed: number;
  /** net XP: won minus lost */
  net: number;
  /** XP lost to failed quests */
  penalty: number;
}

export function summariseDay(r: { quests: { done: boolean; xp: number }[] }): DaySummary {
  let won = 0;
  let lost = 0;
  let completed = 0;
  let failed = 0;
  for (const q of r.quests) {
    if (q.done) { won += q.xp; completed++; } else { lost += q.xp; failed++; }
  }
  return { completed, failed, net: won - lost, penalty: lost };
}

export interface DomainSummary {
  gained: number;
  lost: number;
  /** newest first, completions only */
  recent: XpEntry[];
  /** domain level at the end of each of the last `days` days, oldest first */
  series: number[];
}

/** Everything the domain sheet shows. `now` is the clock; the window is the last 30 days. */
export function summariseDomain(g: GameState, domainId: string, now: number, days = 30): DomainSummary {
  const DAY = 24 * 60 * 60 * 1000;
  const since = now - days * DAY;
  const mine = g.xpLog.filter((e) => e.domainId === domainId);
  let gained = 0;
  let lost = 0;
  for (const e of mine) {
    if (e.at < since) continue;
    if (e.amount > 0) gained += e.amount;
    else lost -= e.amount;
  }
  const recent = mine.filter((e) => e.amount > 0).sort((a, b) => b.at - a.at).slice(0, 6);
  const current = g.domains.find((d) => d.id === domainId)?.level ?? 1;
  const series: number[] = [];
  for (let i = days - 1; i >= 0; i--) {
    const end = now - i * DAY;
    let level = -1;
    for (const e of mine) if (e.at <= end) level = e.levelAfter;
    if (level < 0) {
      // before the first entry: use the oldest known level (or the current one)
      level = mine.length > 0 ? mine[0].levelAfter : current;
    }
    series.push(level);
  }
  return { gained, lost, recent, series };
}

/** Remove everything that belongs to a domain from the history (used when a domain is deleted). */
export function wipeDomainHistory(g: GameState, domainId: string): Pick<GameState, "days" | "xpLog"> {
  const days = g.days
    .map((r) => ({ ...r, quests: r.quests.filter((q) => q.domainId !== domainId) }))
    .filter((r) => r.quests.length > 0);
  return { days, xpLog: g.xpLog.filter((e) => e.domainId !== domainId) };
}
