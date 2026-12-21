import type { GameEvent } from "./events";
import { logRanks, logXp } from "./history";
import { applyXp, mainProgress, mainShare, type MainLevel } from "./levels";
import { rankForLevel } from "./ranks";
import { DAILY_DRACHMAE, DAILY_XP, RANK_ORDER } from "./rules";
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

/** Main level / rank events caused by the main level moving from `before` to `after`. */
export function standingEvents(before: MainLevel, after: MainLevel, lost = 0): GameEvent[] {
  const b = mainProgress(before);
  const a = mainProgress(after);
  const events: GameEvent[] = [];
  if (a.level > b.level) events.push({ type: "levelUp", from: b.level, to: a.level, nextAt: a.need });
  if (a.level < b.level) events.push({ type: "levelDown", from: b.level, to: a.level, lost });
  const rb = rankForLevel(b.level);
  const ra = rankForLevel(a.level);
  if (RANK_ORDER.indexOf(ra) > RANK_ORDER.indexOf(rb)) events.push({ type: "rankUp", from: rb, to: ra });
  if (RANK_ORDER.indexOf(ra) < RANK_ORDER.indexOf(rb)) events.push({ type: "rankDown", from: rb, to: ra });
  return events;
}

/** Add (or, when negative, take away) XP in one domain. A card that says +50 gives that domain exactly +50.
 * The main level moves separately, with `gainMain`. */
export function gainXp(domains: Domain[], domainId: string, delta: number): Domain[] {
  if (!domains.some((x) => x.id === domainId)) return domains;
  return domains.map((x) => (x.id === domainId ? { ...x, ...applyXp({ level: x.level, xp: x.xp }, delta).next } : x));
}

/** The main level's share of XP earned (or lost) in a domain: see `mainShare`. */
export function gainMain(main: MainLevel, domains: Domain[], domainId: string, delta: number): MainLevel {
  return applyXp(main, mainShare(domains, domainId, delta)).next;
}

/** The player completed a daily quest (after the 1.2 s press-and-hold). */
export function completeDaily(g: GameState, questId: string, at: number = Date.now()): ActionResult {
  const q = g.dailyQuests.find((x) => x.id === questId);
  if (!q || q.done || q.startsTomorrow) return { state: g, events: [] };
  const xp = dailyXp(q);
  const drachmae = DAILY_DRACHMAE[q.rank] ?? 0;
  const before = mainProgress(g.main);
  const domains = gainXp(g.domains, q.domainId, xp);
  const main = gainMain(g.main, g.domains, q.domainId, xp);
  const after = mainProgress(main);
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
    ...standingEvents(g.main, main),
  ];
  return {
    state: {
      ...g,
      domains,
      main,
      drachmae: g.drachmae + drachmae,
      dailyQuests: g.dailyQuests.map((x) => (x.id === questId ? { ...x, done: true } : x)),
      xpLog: logXp(g, domains, { at, domainId: q.domainId, source: "daily", name: q.name, amount: xp }),
      rankHistory: logRanks(g, events, at),
    },
    events,
  };
}

