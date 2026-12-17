import { MAX_LEVEL, MIN_LEVEL, WEIGHT_MAX, WEIGHT_MIN, xpToNextLevel } from "./rules";

export interface DomainProgress {
  level: number;
  /** XP inside the current level, 0 .. xpToNextLevel(level) - 1 */
  xp: number;
}

export interface LevelChange {
  /** Domain state after the change. */
  next: DomainProgress;
  /** Whole levels gained (positive) or lost (negative). */
  levelDelta: number;
}

/** Add (or remove, when negative) XP to a domain. Carries leftovers across levels. */
export function applyXp(domain: DomainProgress, delta: number): LevelChange {
  let { level, xp } = domain;
  xp += delta;
  while (level < MAX_LEVEL && xp >= xpToNextLevel(level)) {
    xp -= xpToNextLevel(level);
    level += 1;
  }
  while (xp < 0 && level > MIN_LEVEL) {
    level -= 1;
    xp += xpToNextLevel(level);
  }
  if (level >= MAX_LEVEL) xp = 0; // nothing above the cap
  if (level <= MIN_LEVEL && xp < 0) xp = 0; // level 1 cannot go lower
  return { next: { level, xp }, levelDelta: level - domain.level };
}

export interface WeightedDomain {
  level: number;
  weight: number;
  /** XP inside the level. Optional: when given, partial progress counts toward the overall level. */
  xp?: number;
}

/** Overall standing: weighted average of each domain's level plus its progress to the next one. */
export interface OverallProgress {
  /** Overall level, 1..100 (the whole part of the weighted average) */
  level: number;
  /** XP inside the overall level (the fractional part, scaled to this level's XP need) */
  xp: number;
  /** XP the overall level needs to reach the next one */
  need: number;
}

export function overallProgress(domains: readonly WeightedDomain[]): OverallProgress {
  let sum = 0;
  let total = 0;
  for (const d of domains) {
    const w = Math.min(WEIGHT_MAX, Math.max(WEIGHT_MIN, d.weight));
    const part = d.level >= MAX_LEVEL ? 0 : (d.xp ?? 0) / xpToNextLevel(d.level);
    sum += (d.level + part) * w;
    total += w;
  }
  if (total === 0) return { level: MIN_LEVEL, xp: 0, need: xpToNextLevel(MIN_LEVEL) };
  const eff = Math.min(MAX_LEVEL, Math.max(MIN_LEVEL, sum / total));
  const level = Math.min(MAX_LEVEL, Math.floor(eff));
  const need = xpToNextLevel(level);
  return { level, xp: level >= MAX_LEVEL ? 0 : Math.min(need - 1, Math.round((eff - level) * need)), need };
}

/** Overall level: weighted average of domain levels, rounded down. No domains -> level 1. */
export function overallLevel(domains: readonly WeightedDomain[]): number {
  return overallProgress(domains).level;
}

/** 0..1 share of the current level already earned. */
export function levelProgress(domain: DomainProgress): number {
  if (domain.level >= MAX_LEVEL) return 1;
  return domain.xp / xpToNextLevel(domain.level);
}
