import { describe, expect, it } from "vitest";
import { buildScenario } from "@/mocks/scenarios";
import { overallProgress } from "./levels";
import { abandonSpecial, acceptSpecial, completeSpecial, createDaily, createSpecial, dailyRanks, expireSpecials, formatCountdown, specialRanks } from "./special";
import { rankGeometry as rankGeometryTest } from "@/lib/fx/overlay-html";

const NOW = 1_700_000_000_000;
const DAY = 86_400_000;
const g0 = () => buildScenario("default", NOW);

describe("daily quests", () => {
  it("a new daily quest starts tomorrow and needs a 2+ letter name", () => {
    expect(createDaily(g0(), { name: "a", domainId: "d-fit", rank: "E" }).error).toBeTruthy();
    const r = createDaily(g0(), { name: "  Meditate  ", domainId: "d-mnd", rank: "E" });
    expect(r.created).toMatchObject({ name: "Meditate", startsTomorrow: true, done: false });
    expect(r.state.dailyQuests).toHaveLength(5);
  });
  it("rejects ranks above C and unknown domains", () => {
    expect(createDaily(g0(), { name: "Big one", domainId: "d-fit", rank: "B" }).error).toBeTruthy();
    expect(createDaily(g0(), { name: "Big one", domainId: "nope", rank: "C" }).error).toBeTruthy();
  });
  it("the domain's own rank decides which dailies it can take (own rank and below, plus one above)", () => {
    const g = { ...g0(), domains: g0().domains.map((d) => (d.id === "d-cre" ? { ...d, level: 3 } : d)) }; // a Peasant (E) domain
    expect(dailyRanks(g, "d-cre").filter((r) => r.open).map((r) => r.rank)).toEqual(["E", "D"]);
    expect(createDaily(g, { name: "Doodle daily", domainId: "d-cre", rank: "D" }).error).toBeUndefined();
    expect(createDaily(g, { name: "Doodle daily", domainId: "d-cre", rank: "C" }).error).toMatch(/locked/);
    expect(createDaily(g, { name: "Doodle daily", domainId: "d-fit", rank: "C" }).error).toBeUndefined(); // Fitness is a Warrior domain
  });
});

describe("special quests", () => {
  it("a Warrior (D) domain can take E, D and C (challenge); B, A, S are locked", () => {
    const r = specialRanks(g0(), "d-fit");
    expect(r.filter((x) => x.open).map((x) => x.rank)).toEqual(["E", "D", "C"]);
    expect(r.find((x) => x.challenge)?.rank).toBe("C");
    expect(createSpecial(g0(), { name: "Too big", domainId: "d-fit", rank: "B", days: 7 }).error).toMatch(/locked/);
  });
  it("each domain has its own rank: a Knight (C) domain opens B, and no domain means nothing is open", () => {
    expect(specialRanks(g0(), "d-car").filter((x) => x.open).map((x) => x.rank)).toEqual(["E", "D", "C", "B"]); // Career is level 18
    expect(createSpecial(g0(), { name: "Big launch", domainId: "d-car", rank: "B", days: 14 }).error).toBeUndefined();
    expect(specialRanks(g0(), "").some((x) => x.open)).toBe(false);
  });
  it("only 1, 3, 7, 14 and 30 day contracts exist", () => {
    for (const days of [60, 90, 2]) expect(createSpecial(g0(), { name: "Too long", domainId: "d-fit", rank: "D", days }).error).toBeTruthy();
    expect(createSpecial(g0(), { name: "A month", domainId: "d-fit", rank: "D", days: 30 }).error).toBeUndefined();
  });
  it("is saved inactive; the timer starts only on accept", () => {
    const c = createSpecial(g0(), { name: "Read a book", domainId: "d-stu", rank: "D", days: 7 });
    expect(c.created).toMatchObject({ status: "inactive", deadlineAt: 0 });
    const a = acceptSpecial(c.state, c.created!.id, NOW);
    const q = a.specialQuests.find((x) => x.id === c.created!.id)!;
    expect(q.status).toBe("active");
    expect(q.deadlineAt).toBe(NOW + 7 * DAY);
    expect(acceptSpecial(a, q.id, NOW + 1)).toBe(a); // can not be accepted twice
  });
  it("completing pays XP and a chest inside the rank's range, chest overlay first", () => {
    const g = g0();
    const r = completeSpecial(g, "s2", NOW, () => 0); // rank D, lowest roll
    expect(r.state.specialQuests.find((q) => q.id === "s2")!.status).toBe("completed");
    // s2 is a 30-day rank D quest: x1.3 on 250 XP and on the 30-70 chest
    expect(r.events[0]).toMatchObject({ type: "chest", rank: "D", drachmae: 39, xp: 325, lo: 39, hi: 91 });
    expect(r.state.drachmae).toBe(g.drachmae + 39);
    expect(r.state.domains.find((d) => d.id === "d-fit")!.xp).toBe(70 + 325 - 240); // level 15 -> 16 (240 XP), 155 left
    expect(overallProgress(r.state.domains).xp).toBeGreaterThan(overallProgress(g.domains).xp - 1);
    expect(completeSpecial(r.state, "s2", NOW).events).toEqual([]); // only once
  });
  it("can not complete an inactive quest or one past its deadline", () => {
    expect(completeSpecial(g0(), "s3", NOW).events).toEqual([]);
    expect(completeSpecial(g0(), "s1", NOW + DAY).events).toEqual([]);
  });
  it("abandoning applies the penalty and counts as failure", () => {
    const g = g0();
    const r = abandonSpecial(g, "s2");
    expect(r.state.specialQuests.find((q) => q.id === "s2")!.status).toBe("abandoned");
    expect(overallProgress(r.state.domains).xp).toBeLessThan(overallProgress(g.domains).xp);
    expect(abandonSpecial(r.state, "s2").state).toBe(r.state);
  });
  it("an expired quest becomes overdue once, with the penalty", () => {
    const g = g0();
    const r = expireSpecials(g, NOW + 2 * 60 * 60 * 1000); // s1 had 100 min left
    expect(r.state.specialQuests.find((q) => q.id === "s1")!.status).toBe("overdue");
    expect(r.state.specialQuests.find((q) => q.id === "s2")!.status).toBe("active");
    expect(expireSpecials(r.state, NOW + 3 * 3600_000).state).toBe(r.state);
  });
  it("a big penalty at low XP can drop the level", () => {
    const g = buildScenario("red", NOW);
    const s = { ...g, specialQuests: [{ id: "x", name: "Risky", domainId: "d-fit", rank: "C" as const, status: "active" as const, durationDays: 1, deadlineAt: NOW + 1000 }] }; // -500 XP
    const r = abandonSpecial(s, "x");
    expect(r.events.some((e) => e.type === "levelDown")).toBe(true);
  });
});

describe("countdown", () => {
  it("shows days and hours from a day away, otherwise hours and minutes", () => {
    expect(formatCountdown(12 * DAY + 4 * 3600_000)).toBe("12D 04H");
    expect(formatCountdown(100 * 60_000)).toBe("01H 40M");
    expect(formatCountdown(-5)).toBe("00H 00M");
  });
});

describe("rank badge geometry", () => {
  it("D to C draws the third edge and keeps two lit", () => {
    const geo = rankGeometryTest(2);
    expect(geo.ex1).toBe(21.5);
    expect(geo.ey2).toBe(22.5);
    expect(String(geo.statics).match(/<line/g)).toHaveLength(2);
  });
});
