import { wipeDomainHistory } from "./history";
import { DAY_END_LOCK_MS, WEIGHT_MAX, WEIGHT_MIN } from "./rules";
import type { Domain, GameState, PendingDomainChange, Player } from "./types";

export const MAX_NICKNAME = 15;
export const MAX_DOMAIN_NAME = 20;
/** A new domain starts at level 1 with a middle weight. */
export const NEW_DOMAIN_WEIGHT = 5;

/** The day can end at one of these local times ("HH:MM", 24h). 12:00 AM is the default. */
export const DAY_END_OPTIONS: readonly string[] = ["21:00", "22:00", "23:00", "00:00", "01:00", "02:00", "03:00", "04:00"];

/** "00:00" -> "12:00 AM" */
export function formatClock(hhmm: string): string {
  const [h, m] = hhmm.split(":").map(Number);
  const hh = h % 12 === 0 ? 12 : h % 12;
  return `${hh}:${String(m).padStart(2, "0")} ${h < 12 ? "AM" : "PM"}`;
}

export interface Result { state: GameState; error?: string }

const slug = (s: string) => s.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "") || "domain";

export const domainNameTaken = (domains: Domain[], name: string, exceptId?: string): boolean =>
  domains.some((d) => d.id !== exceptId && d.name.trim().toLowerCase() === name.trim().toLowerCase());

export function addDomain(g: GameState, name: string): Result {
  const n = name.trim().slice(0, MAX_DOMAIN_NAME);
  if (n.length === 0) return { state: g, error: "Enter a name" };
  if (domainNameTaken(g.domains, n)) return { state: g, error: "That domain already exists" };
  let id = `d-${slug(n)}`;
  for (let i = 2; g.domains.some((d) => d.id === id); i++) id = `d-${slug(n)}-${i}`;
  return { state: { ...g, domains: [...g.domains, { id, name: n, weight: NEW_DOMAIN_WEIGHT, level: 1, xp: 0 }] } };
}

const clampWeight = (w: number): number => Math.max(WEIGHT_MIN, Math.min(WEIGHT_MAX, Math.round(w)));

/** The scheduled change for a domain, if any. */
export const pendingChange = (g: GameState, id: string): PendingDomainChange | undefined => g.pendingDomainChanges.find((c) => c.domainId === id);

const withChange = (g: GameState, c: PendingDomainChange): GameState => ({ ...g, pendingDomainChanges: [...g.pendingDomainChanges.filter((x) => x.domainId !== c.domainId), c] });

/** A weight change is scheduled for the next day end (after that day's penalties), so it can not be used to dodge a demotion.
 * Choosing the current weight again cancels the scheduled change. A domain that is scheduled for deletion keeps its schedule. */
export function setDomainWeight(g: GameState, id: string, weight: number): GameState {
  const d = g.domains.find((x) => x.id === id);
  if (!d || pendingChange(g, id)?.kind === "delete") return g;
  const w = clampWeight(weight);
  if (w === d.weight) return cancelDomainChange(g, id);
  return withChange(g, { domainId: id, kind: "weight", weight: w });
}

/** Schedule a domain for deletion at the next day end. At least one domain must stay. */
export function scheduleDeleteDomain(g: GameState, id: string): Result {
  if (!g.domains.some((d) => d.id === id)) return { state: g };
  const staying = g.domains.filter((d) => d.id !== id && pendingChange(g, d.id)?.kind !== "delete").length;
  if (staying < 1) return { state: g, error: "At least one domain is required" };
  return { state: withChange(g, { domainId: id, kind: "delete" }) };
}

export const cancelDomainChange = (g: GameState, id: string): GameState => ({ ...g, pendingDomainChanges: g.pendingDomainChanges.filter((c) => c.domainId !== id) });

/** The domains as they will be once the scheduled changes apply (for the "at day end" preview). */
export function domainsAfterChanges(g: GameState): Domain[] {
  return applyDomainChanges(g).domains;
}

/** Apply every scheduled change now (called at the day end) and clear the schedule. */
export function applyDomainChanges(g: GameState): GameState {
  let s: GameState = { ...g, pendingDomainChanges: [] };
  for (const c of g.pendingDomainChanges) {
    if (!s.domains.some((d) => d.id === c.domainId)) continue;
    if (c.kind === "weight") {
      s = { ...s, domains: s.domains.map((d) => (d.id === c.domainId ? { ...d, weight: clampWeight(c.weight ?? d.weight) } : d)) };
    } else {
      const r = deleteDomain(s, c.domainId);
      if (!r.error) s = r.state;
    }
  }
  return s;
}

/** Deleting a domain right now (used at the day end) wipes its quests, XP history, day records and special-quest log entries. At least one domain must stay. */
export function deleteDomain(g: GameState, id: string): Result {
  if (!g.domains.some((d) => d.id === id)) return { state: g };
  if (g.domains.length <= 1) return { state: g, error: "At least one domain is required" };
  const hist = wipeDomainHistory(g, id);
  return {
    state: {
      ...g,
      domains: g.domains.filter((d) => d.id !== id),
      dailyQuests: g.dailyQuests.filter((q) => q.domainId !== id),
      specialQuests: g.specialQuests.filter((q) => q.domainId !== id),
      ...hist,
    },
  };
}

export interface IdentityInput {
  nickname: string;
  realName: string;
  dateOfBirth: string;
  gender: string;
  weight: string;
  height: string;
}

export interface IdentityErrors { nickname: string; realName: string; weight: string; height: string }

/** Profile uses the same ranges as onboarding, plus a required nickname (1 to 15 characters). */
export function validateIdentity(i: IdentityInput): { errors: IdentityErrors; valid: boolean } {
  const errors: IdentityErrors = { nickname: "", realName: "", weight: "", height: "" };
  if (i.nickname.trim().length === 0) errors.nickname = "ENTER A NICKNAME";
  if (i.realName.trim().length === 0) errors.realName = "ENTER YOUR NAME";
  const w = parseFloat(i.weight);
  const h = parseFloat(i.height);
  if (!(w >= 20 && w <= 400)) errors.weight = "ENTER 20 TO 400 KG";
  if (!(h >= 80 && h <= 260)) errors.height = "ENTER 80 TO 260 CM";
  return { errors, valid: !errors.nickname && !errors.realName && !errors.weight && !errors.height };
}

export function updatePlayer(g: GameState, i: IdentityInput, avatar?: Pick<Player, "avatarId" | "avatarUrl">): Result {
  const { valid } = validateIdentity(i);
  if (!valid) return { state: g, error: "Check the highlighted fields" };
  const player: Player = {
    ...g.player,
    ...(avatar ?? {}),
    nickname: i.nickname.trim().slice(0, MAX_NICKNAME),
    realName: i.realName.trim(),
    dateOfBirth: i.dateOfBirth,
    gender: i.gender,
    weightKg: parseFloat(i.weight),
    heightCm: parseFloat(i.height),
  };
  return { state: { ...g, player } };
}

/** Choose a new day-end time. It is refused in the last hour of the day and starts with the next day. */
export function setDayEnd(g: GameState, hhmm: string, now: number): Result {
  if (!DAY_END_OPTIONS.includes(hhmm)) return { state: g, error: "Choose a time from the list" };
  if (g.dayEndsAt - now <= DAY_END_LOCK_MS) return { state: g, error: "Locked in the last hour of the day" };
  const same = hhmm === g.settings.dayEnd;
  return { state: { ...g, settings: { ...g.settings, nextDayEnd: same ? undefined : hhmm } } };
}

/** The JSON a backup contains: the whole session, nothing else. */
export function buildBackup(g: GameState, now: number) {
  return {
    app: "LevelUp",
    version: "0.1",
    exportedAt: new Date(now).toISOString(),
    player: g.player,
    settings: g.settings,
    drachmae: g.drachmae,
    main: g.main,
    domains: g.domains,
    pendingDomainChanges: g.pendingDomainChanges,
    dailyQuests: g.dailyQuests,
    specialQuests: g.specialQuests,
    potions: g.potions,
    retired: g.retired,
    inventory: g.inventory,
    history: { days: g.days, xpLog: g.xpLog, rankHistory: g.rankHistory },
  };
}
