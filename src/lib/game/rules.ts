/* Game numbers. Agreed 2026-12-17, see backend-logic.md. The server copy is backend/app/game/rules.py:
   change both together (the parity tests fail if they differ). */

export type RankId = "E" | "D" | "C" | "B" | "A" | "S";

export const RANK_ORDER: readonly RankId[] = ["E", "D", "C", "B", "A", "S"];

export const RANKS: Record<RankId, { title: string; minLevel: number; maxLevel: number }> = {
  E: { title: "Peasant", minLevel: 1, maxLevel: 5 },
  D: { title: "Warrior", minLevel: 6, maxLevel: 15 },
  C: { title: "Knight", minLevel: 16, maxLevel: 30 },
  B: { title: "King", minLevel: 31, maxLevel: 50 },
  A: { title: "Monarch", minLevel: 51, maxLevel: 75 },
  S: { title: "Shadow Monarch", minLevel: 76, maxLevel: 100 },
};

export const MAX_LEVEL = 100;
export const MIN_LEVEL = 1;

/** XP a domain needs to go from level L to L + 1, for L = 1..99:
 *  round(100 x 1.06^L x min(1, 0.3 + 0.07 L)). A fixed table, so TypeScript and Python can never round differently. */
const LEVEL_XP: readonly number[] = [
  39, 49, 61, 73, 87, 102, 119, 137, 157, 179,
  190, 201, 213, 226, 240, 254, 269, 285, 303, 321,
  340, 360, 382, 405, 429, 455, 482, 511, 542, 574,
  609, 645, 684, 725, 769, 815, 864, 915, 970, 1029,
  1090, 1156, 1225, 1299, 1376, 1459, 1547, 1639, 1738, 1842,
  1953, 2070, 2194, 2326, 2465, 2613, 2770, 2936, 3112, 3299,
  3497, 3706, 3929, 4165, 4414, 4679, 4960, 5258, 5573, 5908,
  6262, 6638, 7036, 7458, 7906, 8380, 8883, 9416, 9981, 10580,
  11214, 11887, 12600, 13357, 14158, 15007, 15908, 16862, 17874, 18946,
  20083, 21288, 22566, 23919, 25355, 26876, 28488, 30198, 32010,
];

export const xpToNextLevel = (level: number): number => LEVEL_XP[Math.min(Math.max(level, MIN_LEVEL), MAX_LEVEL - 1) - 1];

/** Domain weights are 1 (minor) to 10 (major). */
export const WEIGHT_MIN = 1;
export const WEIGHT_MAX = 10;

/** Daily quest XP gained on completion / lost on failure (same amount). Ranks above C are not used for dailies. */
export const DAILY_XP: Partial<Record<RankId, number>> = { E: 15, D: 30, C: 50 };
export const DAILY_DRACHMAE: Partial<Record<RankId, number>> = { E: 6, D: 9, C: 12 };

/** Special quest base XP (a 1-day quest). Gained on completion, lost on failure. See DURATION_BONUS. */
export const SPECIAL_XP: Record<RankId, number> = { E: 100, D: 250, C: 500, B: 1200, A: 3000, S: 7000 };

/** Longer contracts pay a little more, as a percentage (whole numbers, so rounding is exact everywhere). */
export const DURATION_BONUS: Record<number, number> = { 1: 100, 3: 105, 7: 110, 14: 120, 30: 130 };

/** Chest Drachmae range per special-quest rank for a 1-day quest (uniform roll, inclusive). Scaled by DURATION_BONUS. */
export const CHEST_RANGE: Record<RankId, readonly [number, number]> = {
  E: [15, 35],
  D: [30, 70],
  C: [60, 120],
  B: [100, 200],
  A: [150, 300],
  S: [250, 500],
};

/** value x percent / 100, rounded half up, in integers. */
export const scalePercent = (value: number, percent: number): number => Math.floor((value * percent + 50) / 100);

/** Special quest XP (reward and penalty) for a rank and duration. */
export const specialXpFor = (rank: RankId, days: number): number => scalePercent(SPECIAL_XP[rank], DURATION_BONUS[days] ?? 100);

/** Chest range for a rank and duration. */
export const chestRangeFor = (rank: RankId, days: number): [number, number] => {
  const [lo, hi] = CHEST_RANGE[rank];
  const p = DURATION_BONUS[days] ?? 100;
  return [scalePercent(lo, p), scalePercent(hi, p)];
};

/** Risk: amber when fewer than this many ms remain in the day and XP is at stake. */
export const AMBER_WINDOW_MS = 2 * 60 * 60 * 1000;

/** The day-end setting is locked for this long before the day ends. */
export const DAY_END_LOCK_MS = 60 * 60 * 1000;

/** Price band a potion's cost must fall inside, per rank (Drachmae, inclusive). */
export const POTION_PRICE_BAND: Record<RankId, readonly [number, number]> = {
  E: [20, 60],
  D: [60, 150],
  C: [150, 350],
  B: [350, 800],
  A: [800, 2000],
  S: [2000, 5000],
};

/** Special quest durations the player can pick, in days. */
export const SPECIAL_DURATIONS: readonly number[] = [1, 3, 7, 14, 30];
/** Daily quests only use these ranks. */
export const DAILY_RANKS: readonly RankId[] = ["C", "D", "E"];
/** Amber warning on a special quest countdown under this many ms. */
export const SPECIAL_WARN_MS = 2 * 60 * 60 * 1000;

/** Potion categories offered in the Create potion form. */
export const POTION_CATEGORIES: readonly string[] = ["Food", "Rest", "Leisure", "Social", "Shopping", "Special"];
