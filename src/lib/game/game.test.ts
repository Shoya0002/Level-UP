import { describe, expect, it } from "vitest";
import { applyXp, levelProgress, overallLevel } from "./levels";
import { eligibility, rankForLevel, rankTitle, rollChest } from "./ranks";
import { CHEST_RANGE, RANK_ORDER, xpToNextLevel } from "./rules";

describe("xp curve", () => {
  it("level 14 needs 500 XP (matches the approved screens)", () => {
    expect(xpToNextLevel(14)).toBe(500);
  });
});

describe("applyXp", () => {
  it("adds XP inside a level", () => {
    const r = applyXp({ level: 14, xp: 340 }, 25);
    expect(r.next).toEqual({ level: 14, xp: 365 });
    expect(r.levelDelta).toBe(0);
  });
  it("levels up and carries the leftover", () => {
    const r = applyXp({ level: 14, xp: 490 }, 25);
    expect(r.next).toEqual({ level: 15, xp: 15 });
    expect(r.levelDelta).toBe(1);
  });
  it("can gain several levels at once", () => {
    const r = applyXp({ level: 1, xp: 0 }, 175 + 200 + 5);
    expect(r.next.level).toBe(3);
    expect(r.next.xp).toBe(5);
  });
  it("levels down when XP goes below 0 and carries the leftover", () => {
    const r = applyXp({ level: 15, xp: 10 }, -25);
    expect(r.next).toEqual({ level: 14, xp: xpToNextLevel(14) - 15 });
    expect(r.levelDelta).toBe(-1);
  });
  it("never drops below level 1 or below 0 XP", () => {
    expect(applyXp({ level: 1, xp: 5 }, -500).next).toEqual({ level: 1, xp: 0 });
  });
  it("stops at level 100", () => {
    const r = applyXp({ level: 100, xp: 0 }, 9999);
    expect(r.next).toEqual({ level: 100, xp: 0 });
    expect(r.levelDelta).toBe(0);
  });
  it("reports progress as a 0..1 share", () => {
    expect(levelProgress({ level: 14, xp: 250 })).toBe(0.5);
    expect(levelProgress({ level: 100, xp: 0 })).toBe(1);
  });
});

describe("overallLevel", () => {
  it("is the weighted average, rounded down", () => {
    expect(overallLevel([{ level: 10, weight: 1 }, { level: 20, weight: 3 }])).toBe(17); // 70/4 = 17.5
  });
  it("is level 1 with no domains", () => {
    expect(overallLevel([])).toBe(1);
  });
  it("clamps to 1..100", () => {
    expect(overallLevel([{ level: 100, weight: 10 }])).toBe(100);
  });
  it("changes when a weight changes", () => {
    const a = overallLevel([{ level: 6, weight: 5 }, { level: 18, weight: 5 }]);
    const b = overallLevel([{ level: 6, weight: 9 }, { level: 18, weight: 1 }]);
    expect(a).toBe(12);
    expect(b).toBe(7);
  });
});

describe("ranks", () => {
  it("maps level to rank at the boundaries", () => {
    const cases: [number, string][] = [[1, "E"], [9, "E"], [10, "D"], [14, "D"], [24, "D"], [25, "C"], [44, "C"], [45, "B"], [64, "B"], [65, "A"], [84, "A"], [85, "S"], [100, "S"]];
    for (const [lvl, rank] of cases) expect(rankForLevel(lvl)).toBe(rank);
  });
  it("level 14 is a Warrior", () => {
    expect(rankTitle(rankForLevel(14))).toBe("Warrior");
  });
  it("eligibility: own rank and below, one above is CHALLENGE, rest locked", () => {
    expect(eligibility("D")).toEqual({ allowed: ["E", "D"], challenge: "C", locked: ["B", "A", "S"] });
    expect(eligibility("S")).toEqual({ allowed: [...RANK_ORDER], challenge: null, locked: [] });
    expect(eligibility("E").challenge).toBe("D");
  });
});

describe("chest roll", () => {
  it("stays inside the range for every rank, at both ends", () => {
    for (const r of RANK_ORDER) {
      const [lo, hi] = CHEST_RANGE[r];
      expect(rollChest(r, () => 0)).toBe(lo);
      expect(rollChest(r, () => 0.999999)).toBe(hi);
    }
  });
});
