import { describe, expect, it } from "vitest";
import { buildScenario } from "@/mocks/scenarios";
import { overallProgress } from "./levels";
import { dayEndLocked, endDay, riskState } from "./day";
import { completeDaily, xpAtStake } from "./quests";

const NOW = Date.UTC(2026, 11, 17, 12, 0, 0);

describe("default scenario matches the approved Home", () => {
  it("is level 14 (Warrior) with about 340 / 500 XP", () => {
    const o = overallProgress(buildScenario("default", NOW).domains);
    expect(o.level).toBe(14);
    expect(o.need).toBe(500);
    expect(o.xp).toBeGreaterThanOrEqual(339);
    expect(o.xp).toBeLessThanOrEqual(341);
  });
});

describe("riskState", () => {
  it("is none with more than 2 hours left", () => {
    expect(riskState(buildScenario("default", NOW), NOW).tone).toBe("none");
  });
  it("is amber under 2 hours with XP at stake", () => {
    const r = riskState(buildScenario("amber", NOW), NOW);
    expect(r.tone).toBe("amber");
    expect(r.riskXp).toBe(90);
  });
  it("is red when failing would cost more than the XP in this level", () => {
    const r = riskState(buildScenario("red", NOW), NOW);
    expect(r.tone).toBe("red");
    expect(r.lowerLevel).toBe(13);
  });
  it("is none once everything is done", () => {
    expect(riskState(buildScenario("cleared", NOW), NOW).tone).toBe("none");
  });
});

describe("completeDaily", () => {
  it("awards XP and Drachmae and marks the quest done", () => {
    const g = buildScenario("default", NOW);
    const r = completeDaily(g, "q1"); // Morning workout, rank C: +40 XP, +20 DR
    expect(r.state.drachmae).toBe(g.drachmae + 20);
    expect(r.state.dailyQuests.find((q) => q.id === "q1")?.done).toBe(true);
    const ev = r.events[0];
    expect(ev.type).toBe("questComplete");
    if (ev.type === "questComplete") {
      // the overall bar moves by the quest's XP (+/- rounding)
      expect(Math.abs(ev.xpTo - ev.xpFrom - 40)).toBeLessThanOrEqual(2);
      expect(ev.xpMax).toBe(500);
    }
    expect(xpAtStake(r.state)).toBe(50);
  });
  it("does nothing twice", () => {
    const g = completeDaily(buildScenario("default", NOW), "q1").state;
    expect(completeDaily(g, "q1").events).toHaveLength(0);
    expect(completeDaily(g, "q4").events).toHaveLength(0); // already done in the scenario
  });
  it("fires a level up event when the overall level rises", () => {
    let g = buildScenario("default", NOW);
    // push Fitness close to the next level so one quest tips the overall level
    g = { ...g, domains: g.domains.map((d) => ({ ...d, xp: Math.max(d.xp, 0), level: d.level + 1 })) };
    const before = overallProgress(g.domains);
    const r = completeDaily({ ...g, domains: g.domains.map((d) => (d.id === "d-fit" ? { ...d, xp: 520 } : d)) }, "q1");
    const after = overallProgress(r.state.domains);
    expect(r.events.some((e) => e.type === "levelUp")).toBe(after.level > before.level);
  });
});

describe("endDay", () => {
  it("builds a partial report and charges the missed quest", () => {
    const g = buildScenario("default", NOW);
    const before = overallProgress(g.domains);
    const r = endDay(g); // default: only Inbox zero done -> 1 of 4
    expect(r.state.pendingReport?.kind).toBe("partial");
    expect(r.state.pendingReport?.done).toBe(1);
    expect(r.state.pendingReport?.xpNet).toBe(10 - 40 - 25 - 25);
    expect(r.state.dailyQuests.every((q) => !q.done)).toBe(true);
    expect(r.state.dayEndsAt).toBe(g.dayEndsAt + 24 * 60 * 60 * 1000);
    expect(overallProgress(r.state.domains).xp).not.toBe(before.xp);
  });
  it("a failed day can drop the level", () => {
    const g = buildScenario("red", NOW);
    const r = endDay({ ...g, dailyQuests: g.dailyQuests.map((q) => ({ ...q, done: false })) });
    expect(r.state.pendingReport?.kind).toBe("failed");
    expect(r.events.some((e) => e.type === "levelDown")).toBe(true);
    expect(overallProgress(r.state.domains).level).toBeLessThan(14);
  });
  it("a perfect day reports perfect", () => {
    const r = endDay(buildScenario("cleared", NOW));
    expect(r.state.pendingReport?.kind).toBe("perfect");
  });
  it("no quests means no report", () => {
    const r = endDay({ ...buildScenario("default", NOW), dailyQuests: [] });
    expect(r.state.pendingReport).toBeNull();
  });
});

describe("day-end lock", () => {
  it("locks in the last hour only", () => {
    const g = { ...buildScenario("default", NOW), dayEndsAt: NOW + 59 * 60 * 1000 };
    expect(dayEndLocked(g, NOW)).toBe(true);
    expect(dayEndLocked({ ...g, dayEndsAt: NOW + 61 * 60 * 1000 }, NOW)).toBe(false);
  });
});
