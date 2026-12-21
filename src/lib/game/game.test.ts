import { describe, expect, it } from "vitest";
import { buildScenario } from "@/mocks/scenarios";
import { applyXp, levelProgress, mainShare, overallLevel } from "./levels";
import { addDomain } from "./profile";
import { completeDaily, gainXp } from "./quests";
import { eligibility, rankForLevel, rankTitle, rollChest } from "./ranks";
import { chestRangeFor, DAILY_DRACHMAE, DAILY_XP, MAX_LEVEL, POTION_PRICE_BAND, RANK_ORDER, SPECIAL_DURATIONS, specialXpFor, xpToNextLevel } from "./rules";

describe("xp curve", () => {
  it("matches the agreed table", () => {
    expect([1, 2, 5, 10, 14, 25, 45, 65, 85, 99].map(xpToNextLevel)).toEqual([39, 49, 87, 179, 226, 429, 1376, 4414, 14158, 32010]);
  });
  it("follows round(100 x 1.06^L x min(1, 0.3 + 0.07 L)) and only ever grows", () => {
    for (let l = 1; l <= 99; l++) {
      const exact = 100 * 1.06 ** l * Math.min(1, 0.3 + 0.07 * l);
      expect(Math.abs(xpToNextLevel(l) - exact)).toBeLessThanOrEqual(0.5001);
      if (l > 1) expect(xpToNextLevel(l)).toBeGreaterThan(xpToNextLevel(l - 1));
    }
  });
  it("needs 563,344 XP in total to climb from level 1 to 100", () => {
    let t = 0;
    for (let l = 1; l < MAX_LEVEL; l++) t += xpToNextLevel(l);
    expect(t).toBe(563_344);
  });
});

describe("applyXp", () => {
  it("adds XP inside a level", () => {
    const r = applyXp({ level: 14, xp: 100 }, 25);
    expect(r.next).toEqual({ level: 14, xp: 125 });
    expect(r.levelDelta).toBe(0);
  });
  it("levels up and carries the leftover", () => {
    const r = applyXp({ level: 14, xp: 210 }, 25);
    expect(r.next).toEqual({ level: 15, xp: 9 });
    expect(r.levelDelta).toBe(1);
  });
  it("can gain several levels at once", () => {
    const r = applyXp({ level: 1, xp: 0 }, 39 + 49 + 5);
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
    expect(levelProgress({ level: 14, xp: 113 })).toBe(0.5);
    expect(levelProgress({ level: 100, xp: 0 })).toBe(1);
  });
});

describe("quest XP goes straight into the quest's domain", () => {
  it("+50 is exactly +50 in that domain, whatever its weight, and nothing else moves", () => {
    const g = buildScenario("default", 1_700_000_000_000);
    for (const id of ["d-fit", "d-cre"]) {
      const before = g.domains.find((d) => d.id === id)!;
      const after = gainXp(g.domains, id, 50);
      const d = after.find((x) => x.id === id)!;
      expect(applyXp({ level: before.level, xp: before.xp }, 50).next).toEqual({ level: d.level, xp: d.xp });
      expect(after.filter((x) => x.id !== id)).toEqual(g.domains.filter((x) => x.id !== id));
    }
    expect(gainXp(g.domains, "d-fit", 50).find((d) => d.id === "d-fit")!.xp).toBe(120); // 70 + 50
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
    const cases: [number, string][] = [[1, "E"], [5, "E"], [6, "D"], [14, "D"], [15, "D"], [16, "C"], [30, "C"], [31, "B"], [50, "B"], [51, "A"], [75, "A"], [76, "S"], [100, "S"]];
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

describe("quest rewards", () => {
  it("daily XP and Drachmae by rank", () => {
    expect(DAILY_XP).toEqual({ E: 15, D: 30, C: 50 });
    expect(DAILY_DRACHMAE).toEqual({ E: 6, D: 9, C: 12 });
  });
  it("special XP for every rank and duration (1, 3, 7, 14, 30 days)", () => {
    expect([...SPECIAL_DURATIONS]).toEqual([1, 3, 7, 14, 30]);
    const table: Record<string, number[]> = {
      E: [100, 105, 110, 120, 130],
      D: [250, 263, 275, 300, 325],
      C: [500, 525, 550, 600, 650],
      B: [1200, 1260, 1320, 1440, 1560],
      A: [3000, 3150, 3300, 3600, 3900],
      S: [7000, 7350, 7700, 8400, 9100],
    };
    for (const r of RANK_ORDER) expect(SPECIAL_DURATIONS.map((d) => specialXpFor(r, d))).toEqual(table[r]);
  });
  it("chest ranges for every rank and duration", () => {
    const table: Record<string, [number, number][]> = {
      E: [[15, 35], [16, 37], [17, 39], [18, 42], [20, 46]],
      D: [[30, 70], [32, 74], [33, 77], [36, 84], [39, 91]],
      C: [[60, 120], [63, 126], [66, 132], [72, 144], [78, 156]],
      B: [[100, 200], [105, 210], [110, 220], [120, 240], [130, 260]],
      A: [[150, 300], [158, 315], [165, 330], [180, 360], [195, 390]],
      S: [[250, 500], [263, 525], [275, 550], [300, 600], [325, 650]],
    };
    for (const r of RANK_ORDER) expect(SPECIAL_DURATIONS.map((d) => chestRangeFor(r, d))).toEqual(table[r]);
  });
  it("potion price bands", () => {
    expect(POTION_PRICE_BAND).toEqual({ E: [20, 60], D: [60, 150], C: [150, 350], B: [350, 800], A: [800, 2000], S: [2000, 5000] });
  });
});

describe("chest roll", () => {
  it("stays inside the range for every rank and duration, at both ends", () => {
    for (const r of RANK_ORDER) {
      for (const d of SPECIAL_DURATIONS) {
        const [lo, hi] = chestRangeFor(r, d);
        expect(rollChest(r, d, () => 0)).toBe(lo);
        expect(rollChest(r, d, () => 0.999999)).toBe(hi);
      }
    }
  });
});

describe("main level XP pool", () => {
  const equal = [{ id: "a", weight: 5 }, { id: "b", weight: 5 }, { id: "c", weight: 5 }];
  it("gets exactly the quest's XP when every weight is equal", () => {
    expect(mainShare(equal, "a", 30)).toBe(30);
  });
  it("gets more from a heavier domain and less from a lighter one", () => {
    const w = [{ id: "a", weight: 10 }, { id: "b", weight: 5 }, { id: "c", weight: 5 }];
    expect(mainShare(w, "a", 30)).toBe(45); // 30 x 10 / (20 / 3)
    expect(mainShare(w, "b", 30)).toBe(23); // 22.5 rounds up
  });
  it("a penalty takes back exactly what the reward gave", () => {
    const w = [{ id: "a", weight: 10 }, { id: "b", weight: 5 }, { id: "c", weight: 5 }];
    expect(mainShare(w, "b", -30)).toBe(-23);
  });
  it("a +30 daily puts +30 on the main bar with equal weights", () => {
    const g = buildScenario("default");
    const even = { ...g, domains: g.domains.map((d) => ({ ...d, weight: 5 })), main: { level: 14, xp: 100 } };
    const r = completeDaily(even, "q2"); // a rank D daily: +30
    expect(r.state.main).toEqual({ level: 14, xp: 130 });
    const ev = r.events[0];
    if (ev.type === "questComplete") expect(ev.xpTo - ev.xpFrom).toBe(30);
  });
  it("adding a domain does not move the main level", () => {
    const g = buildScenario("default");
    expect(addDomain(g, "Music").state.main).toEqual(g.main);
  });
});
