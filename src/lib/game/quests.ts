import type { GameEvent } from "./events";
import { logRanks, logXp } from "./history";
import { applyXp, overallProgress } from "./levels";
import { rankForLevel } from "./ranks";
import { DAILY_DRACHMAE, DAILY_XP, RANK_ORDER, xpToNextLevel } from "./rules";
import type { DailyQuest, Domain, GameState } from "./types";

export interface ActionResult {
  state: GameState;
  events: GameEvent[];
}

/** Daily quests that count today (new ones start tomorrow). */
export const activeDailies = (g: GameState): DailyQuest[] => g.dailyQuests.filter((q) => !q.startsTomorrow);
export const pendingDailies = (g: GameState): DailyQuest[] => activeDailies(g).filter((q) => !q.done);
export const dailyXp = (q: DailyQuest): number => DAILY_XP[q.rank] ?? 0;

/** XP the player could lose if every pending daily quest is failed. */
export const xpAtStake = (g: GameState): number => pendingDailies(g).reduce((a, q) => a + dailyXp(q), 0);

/** Overall level / XP / rank events caused by moving from one set of domains to another. */
export function standingEvents(before: Domain[], after: Domain[], lost = 0): GameEvent[] {
  const b = overallProgress(before);
  const a = overallProgress(after);
  const events: GameEvent[] = [];
  if (a.level > b.level) events.push({ type: "levelUp", from: b.level, to: a.level, nextAt: a.need });
  if (a.level < b.level) events.push({ type: "levelDown", from: b.level, to: a.level, lost });
  const rb = rankForLevel(b.level);
  const ra = rankForLevel(a.level);
  if (RANK_ORDER.indexOf(ra) > RANK_ORDER.indexOf(rb)) events.push({ type: "rankUp", from: rb, to: ra });
  if (RANK_ORDER.indexOf(ra) < RANK_ORDER.indexOf(rb)) events.push({ type: "rankDown", from: rb, to: ra });
  return events;
}

/**
 * Move the player's overall XP by `masterDelta` (the number shown on screen, e.g. +40 for a rank C quest).
 * The overall level is a weighted average of domain levels, so a domain has to move more than the overall bar does:
 * the domain gets masterDelta x (total weight / its weight) x (its level need / the overall level need).
 * That way the bar on Home moves by exactly the quest's XP, and a heavier domain needs less XP per overall point.
 */
export function gainXp(domains: Domain[], domainId: string, masterDelta: number): Domain[] {
  const d = domains.find((x) => x.id === domainId);
  if (!d) return domains;
  const totalWeight = domains.reduce((a, x) => a + x.weight, 0);
  const needMaster = overallProgress(domains).need;
  const factor = (totalWeight / d.weight) * (xpToNextLevel(d.level) / needMaster);
  const delta = Math.round(masterDelta * factor);
  return domains.map((x) => (x.id === domainId ? { ...x, ...applyXp({ level: x.level, xp: x.xp }, delta).next } : x));
}

/** The player completed a daily quest (after the 1.2 s press-and-hold). */
export function completeDaily(g: GameState, questId: string, at: number = Date.now()): ActionResult {
  const q = g.dailyQuests.find((x) => x.id === questId);
  if (!q || q.done || q.startsTomorrow) return { state: g, events: [] };
  const xp = dailyXp(q);
  const drachmae = DAILY_DRACHMAE[q.rank] ?? 0;
  const before = overallProgress(g.domains);
  const domains = gainXp(g.domains, q.domainId, xp);
  const after = overallProgress(domains);
  const leveled = after.level > before.level;
  const domainName = g.domains.find((d) => d.id === q.domainId)?.name ?? "";
  const xpTo = leveled ? before.need : after.xp;
  const events: GameEvent[] = [
    {
      type: "questComplete",
      questName: q.name,
      domainName,
      rank: q.rank,
      xp,
      drachmae,
      xpFrom: before.xp,
      xpTo,
      xpMax: before.need,
      toNext: Math.max(0, before.need - xpTo),
      nextLevel: before.level + 1,
    },
    ...standingEvents(g.domains, domains),
  ];
  return {
    state: {
      ...g,
      domains,
      drachmae: g.drachmae + drachmae,
      dailyQuests: g.dailyQuests.map((x) => (x.id === questId ? { ...x, done: true } : x)),
      xpLog: logXp(g, domains, { at, domainId: q.domainId, source: "daily", name: q.name, amount: xp }),
      rankHistory: logRanks(g, events, at),
    },
    events,
  };
}

