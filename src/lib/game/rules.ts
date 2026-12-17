/* All PLACEHOLDER game numbers live here, so they are easy to tune later.
   (Real formulas are still an open decision in requirements.md.) */

export type RankId = "E" | "D" | "C" | "B" | "A" | "S";

export const RANK_ORDER: readonly RankId[] = ["E", "D", "C", "B", "A", "S"];

export const RANKS: Record<RankId, { title: string; minLevel: number; maxLevel: number }> = {
  E: { title: "Peasant", minLevel: 1, maxLevel: 9 },
  D: { title: "Warrior", minLevel: 10, maxLevel: 24 },
  C: { title: "Knight", minLevel: 25, maxLevel: 44 },
  B: { title: "King", minLevel: 45, maxLevel: 64 },
  A: { title: "Monarch", minLevel: 65, maxLevel: 84 },
  S: { title: "Shadow Monarch", minLevel: 85, maxLevel: 100 },
};

export const MAX_LEVEL = 100;
export const MIN_LEVEL = 1;

/** XP a domain needs to go from `level` to `level + 1`. Level 14 -> 500. */
export const xpToNextLevel = (level: number): number => 150 + 25 * level;

/** Domain weights are 1 (minor) to 10 (major). */
export const WEIGHT_MIN = 1;
export const WEIGHT_MAX = 10;

/** Daily quest XP gained on completion / lost on failure (same amount). Ranks above C are not used for dailies. */
export const DAILY_XP: Partial<Record<RankId, number>> = { E: 10, D: 25, C: 40 };
export const DAILY_DRACHMAE: Partial<Record<RankId, number>> = { E: 5, D: 12, C: 20 };

/** Special quest XP reward / penalty (same amount). */
export const SPECIAL_XP: Record<RankId, number> = { E: 50, D: 100, C: 200, B: 300, A: 500, S: 800 };

/** Chest Drachmae range per special-quest rank (uniform roll, inclusive). */
export const CHEST_RANGE: Record<RankId, readonly [number, number]> = {
  E: [10, 30],
  D: [20, 50],
  C: [40, 80],
  B: [60, 120],
  A: [100, 200],
  S: [200, 400],
};

/** Risk: amber when fewer than this many ms remain in the day and XP is at stake. */
export const AMBER_WINDOW_MS = 2 * 60 * 60 * 1000;

/** The day-end setting is locked for this long before the day ends. */
export const DAY_END_LOCK_MS = 60 * 60 * 1000;

export const POTION_PRICE_MIN = 1;
export const POTION_PRICE_MAX = 9999;

/** Special quest durations the player can pick, in days. */
export const SPECIAL_DURATIONS: readonly number[] = [1, 3, 7, 14, 30, 60, 90];
/** Daily quests only use these ranks. */
export const DAILY_RANKS: readonly RankId[] = ["C", "D", "E"];
/** Amber warning on a special quest countdown under this many ms. */
export const SPECIAL_WARN_MS = 2 * 60 * 60 * 1000;

/** Potion categories offered in the Create potion form. */
export const POTION_CATEGORIES: readonly string[] = ["Food", "Rest", "Leisure", "Social", "Shopping", "Special"];
