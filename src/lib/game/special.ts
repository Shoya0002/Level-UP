import type { GameEvent } from "./events";
import { logRanks, logXp } from "./history";
import { eligibility, rankForLevel, rollChest } from "./ranks";
import { gainMain, gainXp, standingEvents, type ActionResult } from "./quests";
import { chestRangeFor, DAILY_RANKS, RANK_ORDER, SPECIAL_DURATIONS, specialXpFor, type RankId } from "./rules";
import type { DailyQuest, GameState, SpecialQuest } from "./types";

const DAY_MS = 24 * 60 * 60 * 1000;
export const MIN_NAME = 2;
export const MAX_NAME = 40;

const nextId = (prefix: string, ids: string[]): string => {
  let n = ids.length + 1;
  while (ids.includes(`${prefix}${n}`)) n++;
  return `${prefix}${n}`;
};

/** XP a special quest pays when completed, and takes away when failed. Longer contracts pay a little more. */
export const specialXp = (rank: RankId, days: number): number => specialXpFor(rank, days);

export interface SpecialRank { rank: RankId; open: boolean; challenge: boolean }
/** All six ranks with whether quests of that rank are open in this domain, and which one is the CHALLENGE.
 * Each domain has its own rank (from its own level): that rank and below are open, plus one above. */
export function specialRanks(g: GameState, domainId: string): SpecialRank[] {
  const d = g.domains.find((x) => x.id === domainId);
  const e = d ? eligibility(rankForLevel(d.level)) : { allowed: [] as RankId[], challenge: null };
  return RANK_ORDER.map((rank) => ({ rank, open: e.allowed.includes(rank) || e.challenge === rank, challenge: e.challenge === rank }));
}

/** Daily quests use ranks C, D and E, and only those the domain's rank allows. */
export const dailyRanks = (g: GameState, domainId: string): SpecialRank[] =>
  specialRanks(g, domainId).filter((r) => DAILY_RANKS.includes(r.rank));

export interface Created<T> { state: GameState; created?: T; error?: string }

export function createDaily(g: GameState, input: { name: string; domainId: string; rank: RankId }): Created<DailyQuest> {
  const name = input.name.trim();
  if (name.length < MIN_NAME) return { state: g, error: "Name is too short" };
  if (!DAILY_RANKS.includes(input.rank)) return { state: g, error: "Daily quests use ranks C, D and E" };
  if (!g.domains.some((d) => d.id === input.domainId)) return { state: g, error: "Choose a domain" };
  if (!dailyRanks(g, input.domainId).find((r) => r.rank === input.rank)?.open) return { state: g, error: "That rank is locked" };
  const q: DailyQuest = { id: nextId("q", g.dailyQuests.map((x) => x.id)), name: name.slice(0, MAX_NAME), domainId: input.domainId, rank: input.rank, done: false, startsTomorrow: true };
  return { state: { ...g, dailyQuests: [...g.dailyQuests, q] }, created: q };
}

export function createSpecial(g: GameState, input: { name: string; domainId: string; rank: RankId; days: number; note?: string }): Created<SpecialQuest> {
  const name = input.name.trim();
  if (name.length < MIN_NAME) return { state: g, error: "Name is too short" };
  if (!g.domains.some((d) => d.id === input.domainId)) return { state: g, error: "Choose a domain" };
  if (!SPECIAL_DURATIONS.includes(input.days)) return { state: g, error: "Choose a duration" };
  if (!specialRanks(g, input.domainId).find((r) => r.rank === input.rank)?.open) return { state: g, error: "That rank is locked" };
  const q: SpecialQuest = { id: nextId("s", g.specialQuests.map((x) => x.id)), name: name.slice(0, MAX_NAME), domainId: input.domainId, rank: input.rank, note: input.note?.trim() || undefined, status: "inactive", durationDays: input.days, deadlineAt: 0 };
  return { state: { ...g, specialQuests: [...g.specialQuests, q] }, created: q };
}

const setStatus = (g: GameState, id: string, patch: Partial<SpecialQuest>): GameState => ({ ...g, specialQuests: g.specialQuests.map((q) => (q.id === id ? { ...q, ...patch } : q)) });

/** The player accepted the contract: the timer starts now. Only inactive quests can be accepted. */
export function acceptSpecial(g: GameState, id: string, now: number): GameState {
  const q = g.specialQuests.find((x) => x.id === id);
  if (!q || q.status !== "inactive") return g;
  return setStatus(g, id, { status: "active", deadlineAt: now + q.durationDays * DAY_MS, acceptedAt: now });
}

/** Failing a special quest (abandon or deadline) costs the same XP it would have paid. */
function penalise(g: GameState, q: SpecialQuest, status: "abandoned" | "overdue", at: number): ActionResult {
  const xp = specialXp(q.rank, q.durationDays);
  const domains = gainXp(g.domains, q.domainId, -xp);
  const main = gainMain(g.main, g.domains, q.domainId, -xp);
  const events = standingEvents(g.main, main, xp);
  return {
    state: {
      ...setStatus(g, q.id, { status, endedAt: at }),
      domains,
      main,
      xpLog: logXp(g, domains, { at, domainId: q.domainId, source: "penalty", name: q.name, amount: -xp }),
      rankHistory: logRanks(g, events, at),
    },
    events,
  };
}

export function abandonSpecial(g: GameState, id: string, at: number = Date.now()): ActionResult {
  const q = g.specialQuests.find((x) => x.id === id);
  if (!q || q.status !== "active") return { state: g, events: [] };
  return penalise(g, q, "abandoned", at);
}

/** Active quests whose deadline passed become overdue and the penalty is applied (once). */
export function expireSpecials(g: GameState, now: number): ActionResult {
  let state = g;
  const events: GameEvent[] = [];
  for (const q of g.specialQuests) {
    if (q.status === "active" && q.deadlineAt > 0 && now > q.deadlineAt) {
      const r = penalise(state, q, "overdue", q.deadlineAt);
      state = r.state;
      events.push(...r.events);
    }
  }
  return { state, events };
}

/** Complete before the deadline: XP + a chest of Drachmae. Order of overlays: chest, then level / rank changes. */
export function completeSpecial(g: GameState, id: string, now: number, rand: () => number = Math.random): ActionResult {
  const q = g.specialQuests.find((x) => x.id === id);
  if (!q || q.status !== "active" || now > q.deadlineAt) return { state: g, events: [] };
  const xp = specialXp(q.rank, q.durationDays);
  const drachmae = rollChest(q.rank, q.durationDays, rand);
  const domains = gainXp(g.domains, q.domainId, xp);
  const main = gainMain(g.main, g.domains, q.domainId, xp);
  const [lo, hi] = chestRangeFor(q.rank, q.durationDays);
  const standing = standingEvents(g.main, main);
  return {
    state: {
      ...setStatus(g, id, { status: "completed", endedAt: now, reward: drachmae }),
      domains,
      main,
      drachmae: g.drachmae + drachmae,
      xpLog: logXp(g, domains, { at: now, domainId: q.domainId, source: "special", name: q.name, amount: xp }),
      rankHistory: logRanks(g, standing, now),
    },
    events: [{ type: "chest", questName: q.name, rank: q.rank, drachmae, xp, lo, hi }, ...standing],
  };
}

/** "12D 04H" from a day away, otherwise "01H 40M" (and "40M" in the last hour is shown as 00H 40M to keep the width stable). */
export function formatCountdown(ms: number): string {
  const s = Math.max(0, Math.floor(ms / 1000));
  const d = Math.floor(s / 86400);
  const h = Math.floor((s % 86400) / 3600);
  const m = Math.floor((s % 3600) / 60);
  const p = (n: number) => String(n).padStart(2, "0");
  return d >= 1 ? `${p(d)}D ${p(h)}H` : `${p(h)}H ${p(m)}M`;
}

/** Edit a saved (inactive) quest. Not allowed after acceptance. The rank can go up, never down. */
export function editSpecial(g: GameState, id: string, input: { name: string; domainId: string; rank: RankId; days: number }): Created<SpecialQuest> {
  const q = g.specialQuests.find((x) => x.id === id);
  if (!q || q.status !== "inactive") return { state: g, error: "Only saved quests can be edited" };
  const name = input.name.trim();
  if (name.length < MIN_NAME) return { state: g, error: "Name is too short" };
  if (!g.domains.some((d) => d.id === input.domainId)) return { state: g, error: "Choose a domain" };
  if (!SPECIAL_DURATIONS.includes(input.days)) return { state: g, error: "Choose a duration" };
  if (!specialRanks(g, input.domainId).find((r) => r.rank === input.rank)?.open) return { state: g, error: "That rank is locked" };
  if (RANK_INDEX(input.rank) < RANK_INDEX(q.rank)) return { state: g, error: "Rank can not be lowered" };
  const next: SpecialQuest = { ...q, name: name.slice(0, MAX_NAME), domainId: input.domainId, rank: input.rank, durationDays: input.days };
  return { state: { ...g, specialQuests: g.specialQuests.map((x) => (x.id === id ? next : x)) }, created: next };
}
const RANK_INDEX = (r: RankId): number => RANK_ORDER.indexOf(r);
