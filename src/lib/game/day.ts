import type { GameEvent } from "./events";
import { dateKey, logRanks, logXp } from "./history";
import { overallProgress } from "./levels";
import { applyDomainChanges } from "./profile";
import { activeDailies, dailyXp, gainXp, pendingDailies, standingEvents, xpAtStake, type ActionResult } from "./quests";
import { AMBER_WINDOW_MS, DAILY_DRACHMAE, DAY_END_LOCK_MS } from "./rules";
import type { DailyReport, GameState } from "./types";

const DAY_MS = 24 * 60 * 60 * 1000;

/** The first moment at "HH:MM" local time that is at least 12 hours after `after` (so a day is never absurdly short). */
export function nextDayEndAt(after: number, hhmm: string): number {
  const [h, m] = hhmm.split(":").map(Number);
  const d = new Date(after);
  d.setHours(h, m, 0, 0);
  while (d.getTime() < after + 12 * 60 * 60 * 1000) d.setDate(d.getDate() + 1);
  return d.getTime();
}

export type RiskTone = "none" | "amber" | "red";

export interface Risk {
  tone: RiskTone;
  /** XP lost if every pending daily quest is failed */
  riskXp: number;
  /** Level the player would drop to (red only) */
  lowerLevel: number;
}

/** amber: under 2 h left and XP at stake. red: failing every pending daily would drop the overall level. */
export function riskState(g: GameState, now: number): Risk {
  const riskXp = xpAtStake(g);
  const overall = overallProgress(g.domains);
  if (riskXp === 0 || g.dayEndsAt - now > AMBER_WINDOW_MS) return { tone: "none", riskXp, lowerLevel: Math.max(1, overall.level - 1) };
  // Play the penalties on a copy, so the warning is exact: it is red only when the overall level really would fall.
  let after = g.domains;
  for (const q of pendingDailies(g)) after = gainXp(after, q.domainId, -dailyXp(q));
  const lowerLevel = overallProgress(after).level;
  if (lowerLevel < overall.level) return { tone: "red", riskXp, lowerLevel };
  return { tone: "amber", riskXp, lowerLevel: overall.level };
}

/** The day-end setting is locked during the last hour of the day. */
export const dayEndLocked = (g: GameState, now: number): boolean => g.dayEndsAt - now <= DAY_END_LOCK_MS;

/** The day is over: failed quests cost XP, a report is built, and the next day starts with a clean list. */
export function endDay(g: GameState): ActionResult {
  const quests = activeDailies(g);
  let domains = g.domains;
  let gained = 0;
  let lost = 0;
  let drachmae = 0;
  let xpLog = g.xpLog;
  for (const q of quests) {
    const xp = dailyXp(q);
    if (q.done) {
      gained += xp;
      drachmae += DAILY_DRACHMAE[q.rank] ?? 0;
    } else {
      lost += xp;
      domains = gainXp(domains, q.domainId, -xp);
      xpLog = logXp({ ...g, xpLog }, domains, { at: g.dayEndsAt, domainId: q.domainId, source: "penalty", name: q.name, amount: -xp });
    }
  }
  const done = quests.filter((q) => q.done).length;
  // Scheduled weight changes and deletions land after the day's penalties, so they can not dodge a demotion.
  const changed = applyDomainChanges({ ...g, domains, xpLog });
  const finalDomains = changed.domains;
  const after = overallProgress(finalDomains);
  // Report the penalties first, then whatever the scheduled changes did on top (a reweight can not hide a demotion).
  const events: GameEvent[] = [...standingEvents(g.domains, domains, lost), ...standingEvents(domains, finalDomains)];
  // A day-end time chosen today starts now: it sets the end of the new day, and then it is the normal time.
  const nextEnd = g.settings.nextDayEnd ? nextDayEndAt(g.dayEndsAt, g.settings.nextDayEnd) : g.dayEndsAt + DAY_MS;
  const settings = g.settings.nextDayEnd ? { ...g.settings, dayEnd: g.settings.nextDayEnd, nextDayEnd: undefined } : g.settings;
  const record = quests.filter((q) => finalDomains.some((d) => d.id === q.domainId));
  const next: GameState = {
    ...changed,
    settings,
    days: record.length === 0 ? changed.days : [...changed.days, { date: dateKey(g.dayEndsAt - 1), quests: record.map((q) => ({ name: q.name, rank: q.rank, domainId: q.domainId, done: q.done, xp: dailyXp(q) })) }],
    rankHistory: logRanks(g, events, g.dayEndsAt),
    dayStart: after,
    dayEndsAt: nextEnd,
    dailyQuests: changed.dailyQuests.map((q) => ({ ...q, done: false, startsTomorrow: false })),
    // expired special quests move to history at the next day end
    specialQuests: changed.specialQuests.map((q) => (q.status === "overdue" ? { ...q, status: "failed" as const } : q)),
  };
  if (quests.length === 0) return { state: next, events };
  const report: DailyReport = {
    kind: done === quests.length ? "perfect" : done === 0 ? "failed" : "partial",
    endedAt: g.dayEndsAt,
    rows: quests.map((q) => ({ name: q.name, rank: q.rank, xp: dailyXp(q), done: q.done })),
    done,
    total: quests.length,
    xpNet: gained - lost,
    drachmae,
    before: g.dayStart,
    after,
    dayStake: quests.reduce((a, q) => a + dailyXp(q), 0),
  };
  return { state: { ...next, pendingReports: [...next.pendingReports, report] }, events };
}
