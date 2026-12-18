import { chestRangeFor, RANKS, RANK_ORDER, type RankId } from "./rules";

export function rankForLevel(level: number): RankId {
  for (const id of RANK_ORDER) {
    if (level <= RANKS[id].maxLevel) return id;
  }
  return "S";
}

export const rankTitle = (rank: RankId): string => RANKS[rank].title;

export interface Eligibility {
  /** Ranks the player can take: their own rank and below. */
  allowed: RankId[];
  /** The one rank above their own (a stretch), or null at the top. */
  challenge: RankId | null;
  /** Ranks that are locked. */
  locked: RankId[];
}

/** Special-quest eligibility: own rank and below, plus one above as CHALLENGE; the rest are locked. */
export function eligibility(playerRank: RankId): Eligibility {
  const i = RANK_ORDER.indexOf(playerRank);
  return {
    allowed: RANK_ORDER.slice(0, i + 1),
    challenge: RANK_ORDER[i + 1] ?? null,
    locked: RANK_ORDER.slice(i + 2),
  };
}

/** Roll a chest for a quest of this rank and duration. `rand` must return a number in [0, 1); injectable for tests. */
export function rollChest(rank: RankId, days: number, rand: () => number = Math.random): number {
  const [lo, hi] = chestRangeFor(rank, days);
  return lo + Math.floor(rand() * (hi - lo + 1));
}
