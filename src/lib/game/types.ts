import type { RankId } from "./rules";

export interface Domain {
  id: string;
  name: string;
  /** 1 (minor) to 10 (major) */
  weight: number;
  level: number;
  /** XP inside the current level */
  xp: number;
}

export interface DailyQuest {
  id: string;
  name: string;
  domainId: string;
  rank: RankId;
  done: boolean;
  /** New quests start tomorrow and do not count today. */
  startsTomorrow?: boolean;
}

/** inactive: saved, no timer yet. active: accepted, timer running. overdue: the deadline passed (penalty applied).
 * completed / failed / abandoned are history (Stats, later) and are not listed on the Quests tab. */
export type SpecialStatus = "inactive" | "active" | "overdue" | "completed" | "failed" | "abandoned";

export interface SpecialQuest {
  id: string;
  name: string;
  domainId: string;
  rank: RankId;
  note?: string;
  status: SpecialStatus;
  /** days the player commits to (chosen in the form) */
  durationDays: number;
  /** epoch ms the timer ends; 0 until the contract is accepted */
  deadlineAt: number;
  /** epoch ms the contract was accepted (history: start of the date range) */
  acceptedAt?: number;
  /** epoch ms it was completed, failed or abandoned (history: end of the date range) */
  endedAt?: number;
  /** Drachmae the chest paid when it was completed (history) */
  reward?: number;
}

/** One ended day, for the Stats grid and day sheet. `date` is the local day, "YYYY-MM-DD". */
export interface DayRecord {
  date: string;
  quests: { name: string; rank: RankId; domainId: string; done: boolean; xp: number }[];
}

/** One XP change, for the domain sheet. Amount is the on-screen (master) XP, signed. */
export interface XpEntry {
  at: number;
  domainId: string;
  source: "daily" | "special" | "penalty";
  name: string;
  amount: number;
  /** The domain's level right after the change (drives the 30-day line). */
  levelAfter: number;
}

export interface RankChange {
  kind: "up" | "down";
  from: RankId;
  to: RankId;
  /** epoch ms */
  at: number;
}

export interface Potion {
  id: string;
  name: string;
  rank: RankId;
  category: string;
  /** short line shown on the card: what it allows */
  effect: string;
  /** when and how it can be used */
  rule: string;
  /** Drachmae, 1 to 9,999 */
  price: number;
}

export interface Player {
  nickname: string;
  realName: string;
  dateOfBirth: string;
  gender: string;
  weightKg: number | null;
  heightCm: number | null;
  avatarId: string;
  /** cropped photo as a data URL when avatarId is "up" (memory only) */
  avatarUrl?: string;
}

export interface Settings {
  questReminders: boolean;
  warnings: boolean;
  /** Local time the day ends, "HH:MM" 24h. Default midnight. */
  dayEnd: string;
  /** A new day-end time chosen today. It starts with the next day, so today's deadline never moves. */
  nextDayEnd?: string;
  /** epoch ms of the last data backup (session only) */
  lastBackupAt?: number;
}

export interface GameState {
  /** false until onboarding finishes */
  onboarded: boolean;
  player: Player;
  settings: Settings;
  drachmae: number;
  domains: Domain[];
  dailyQuests: DailyQuest[];
  specialQuests: SpecialQuest[];
  /** Potions the player has listed in the Marketplace. */
  potions: Potion[];
  /** Potions whose listing was removed while the player still owns copies (they stay usable). */
  retired: Potion[];
  /** Potions the player owns: potion id -> quantity. */
  inventory: Record<string, number>;
  /** History (Stats): one record per ended day, XP changes, and rank promotions / demotions. Oldest first. */
  days: DayRecord[];
  xpLog: XpEntry[];
  rankHistory: RankChange[];
  /** epoch ms: "now" for this state, and when the current day ends. */
  now: number;
  dayEndsAt: number;
  /** Overall standing at the start of today (the Daily Report compares it with the end of the day). */
  dayStart: { level: number; xp: number; need: number };
  /** A day ended and the player has not seen the report yet: Home shows it first. */
  pendingReport: DailyReport | null;
}

export interface DailyReport {
  kind: "perfect" | "partial" | "failed";
  /** epoch ms the day ended */
  endedAt: number;
  rows: { name: string; rank: RankId; xp: number; done: boolean }[];
  done: number;
  total: number;
  /** XP won minus XP lost over the day */
  xpNet: number;
  drachmae: number;
  before: { level: number; xp: number; need: number };
  after: { level: number; xp: number; need: number };
  /** XP a fully failed day would cost (used for the level-down warning) */
  dayStake: number;
}

export type ScenarioId = "default" | "newPlayer" | "amber" | "red" | "cleared" | "level100" | "dayEnded" | "emptyQuests" | "overdue" | "poor" | "emptyMarket" | "fresh";
