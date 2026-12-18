import { describe, expect, it } from "vitest";
import { buildScenario } from "@/mocks/scenarios";
import { overallProgress } from "./levels";
import { applyDomainChanges, scheduleDeleteDomain, setDomainWeight } from "./profile";
import { dayEndLocked, endDay, riskState } from "./day";
import { completeDaily, xpAtStake } from "./quests";

const NOW = Date.UTC(2026, 11, 17, 12, 0, 0);

describe("default scenario matches the approved Home", () => {
  it("is level 14 (Warrior) with about half the level's XP", () => {
    const o = overallProgress(buildScenario("default", NOW).domains);
    expect(o.level).toBe(14);
    expect(o.need).toBe(226);
    expect(o.xp).toBeGreaterThanOrEqual(113);
    expect(o.xp).toBeLessThanOrEqual(115);
  });
});

describe("riskState", () => {
  it("is none with more than 2 hours left", () => {
    expect(riskState(buildScenario("default", NOW), NOW).tone).toBe("none");
  });
  it("is amber under 2 hours with XP at stake", () => {
    const r = riskState(buildScenario("amber", NOW), NOW);
    expect(r.tone).toBe("amber");
    expect(r.riskXp).toBe(110); // C 50 + D 30 + D 30
  });
  it("is red only when failing every pending quest would really lower the overall level", () => {
    const r = riskState(buildScenario("red", NOW), NOW);
    expect(r.tone).toBe("red");
    expect(r.lowerLevel).toBe(13);
  });
  it("stays amber when the overall level would survive the penalties", () => {
    const g = buildScenario("red", NOW);
    // 200 XP into every level-14 domain is a cushion: 110 XP of penalties spread over three domains do not cross a level
    const padded = { ...g, domains: g.domains.map((d) => ({ ...d, xp: 200 })) };
    expect(riskState(padded, NOW).tone).toBe("amber");
  });
  it("is none once everything is done", () => {
    expect(riskState(buildScenario("cleared", NOW), NOW).tone).toBe("none");
  });
});

describe("completeDaily", () => {
  it("awards XP to the quest's domain and Drachmae, and marks the quest done", () => {
    const g = buildScenario("default", NOW);
    const r = completeDaily(g, "q1"); // Morning workout, rank C: +50 XP in Fitness, +12 DR
    expect(r.state.drachmae).toBe(g.drachmae + 12);
    expect(r.state.dailyQuests.find((q) => q.id === "q1")?.done).toBe(true);
    expect(r.state.domains.find((d) => d.id === "d-fit")?.xp).toBe(120); // 70 + 50
    const ev = r.events[0];
    expect(ev.type).toBe("questComplete");
    if (ev.type === "questComplete") {
      expect(ev.xp).toBe(50);
      expect(ev.xpTo).toBeGreaterThan(ev.xpFrom); // the overall bar moves by its weighted share
      expect(ev.xpMax).toBe(226);
    }
    expect(xpAtStake(r.state)).toBe(60); // two D quests left
  });
  it("does nothing twice", () => {
    const g = completeDaily(buildScenario("default", NOW), "q1").state;
    expect(completeDaily(g, "q1").events).toHaveLength(0);
    expect(completeDaily(g, "q4").events).toHaveLength(0); // already done in the scenario
  });
  it("fires a level up event when the overall level rises", () => {
    const g = buildScenario("default", NOW);
    // every domain is one XP short of level 15, so +50 in Fitness lifts the weighted average past 15
    const edge = { ...g, domains: g.domains.map((d) => ({ ...d, level: 14, xp: 225 })) };
    const r = completeDaily(edge, "q1");
    expect(overallProgress(edge.domains).level).toBe(14);
    expect(overallProgress(r.state.domains).level).toBe(15);
    expect(r.events.some((e) => e.type === "levelUp")).toBe(true);
  });
});

describe("endDay", () => {
  it("builds a partial report and charges the missed quests", () => {
    const g = buildScenario("default", NOW);
    const before = overallProgress(g.domains);
    const r = endDay(g); // default: only Inbox zero done -> 1 of 4
    const report = r.state.pendingReports[0];
    expect(report.kind).toBe("partial");
    expect(report.done).toBe(1);
    expect(report.xpNet).toBe(15 - 50 - 30 - 30);
    expect(report.dayStake).toBe(125);
    expect(r.state.dailyQuests.every((q) => !q.done)).toBe(true);
    expect(r.state.dayEndsAt).toBe(g.dayEndsAt + 24 * 60 * 60 * 1000);
    expect(overallProgress(r.state.domains).xp).not.toBe(before.xp);
  });
  it("a failed day can drop the level", () => {
    const g = buildScenario("red", NOW);
    const r = endDay({ ...g, dailyQuests: g.dailyQuests.map((q) => ({ ...q, done: false })) });
    expect(r.state.pendingReports[0].kind).toBe("failed");
    expect(r.events.some((e) => e.type === "levelDown")).toBe(true);
    expect(overallProgress(r.state.domains).level).toBeLessThan(14);
  });
  it("a perfect day reports perfect", () => {
    const r = endDay(buildScenario("cleared", NOW));
    expect(r.state.pendingReports[0].kind).toBe("perfect");
  });
  it("no quests means no report", () => {
    const r = endDay({ ...buildScenario("default", NOW), dailyQuests: [] });
    expect(r.state.pendingReports).toEqual([]);
  });
  it("reports queue up when days end one after another", () => {
    const first = endDay(buildScenario("default", NOW)).state;
    const second = endDay({ ...first, dailyQuests: first.dailyQuests.map((q) => ({ ...q, done: true })) }).state;
    expect(second.pendingReports.map((r) => r.kind)).toEqual(["partial", "perfect"]);
    expect(second.pendingReports[0].endedAt).toBeLessThan(second.pendingReports[1].endedAt);
  });
});

describe("scheduled domain changes apply at the day end, after the penalties", () => {
  it("a reweight does nothing until the day ends, then applies once", () => {
    let g = buildScenario("default", NOW);
    g = setDomainWeight(g, "d-fit", 1);
    expect(g.domains.find((d) => d.id === "d-fit")?.weight).toBe(8);
    const r = endDay(g).state;
    expect(r.domains.find((d) => d.id === "d-fit")?.weight).toBe(1);
    expect(r.pendingDomainChanges).toEqual([]);
  });
  it("a scheduled deletion wipes the domain at the day end, and its quests with it", () => {
    let g = buildScenario("default", NOW);
    g = scheduleDeleteDomain(g, "d-fin").state; // Finance owns the "Budget review" daily
    expect(g.domains.some((d) => d.id === "d-fin")).toBe(true);
    const r = endDay(g).state;
    expect(r.domains.some((d) => d.id === "d-fin")).toBe(false);
    expect(r.dailyQuests.some((q) => q.domainId === "d-fin")).toBe(false);
    expect(r.xpLog.some((e) => e.domainId === "d-fin")).toBe(false);
  });
  it("can not dodge a demotion: the penalties land first, and the level-down is still reported", () => {
    const base = buildScenario("red", NOW); // every domain level 14, 0 XP; three dailies pending
    let g = { ...base, dailyQuests: base.dailyQuests.map((q) => ({ ...q, done: false })) };
    g = setDomainWeight(g, "d-car", 10); // would help a little, but only after the penalty
    const r = endDay(g);
    expect(r.events[0].type).toBe("levelDown");
  });
  it("applyDomainChanges keeps at least one domain", () => {
    const g = buildScenario("default", NOW);
    const all = { ...g, pendingDomainChanges: g.domains.map((d) => ({ domainId: d.id, kind: "delete" as const })) };
    expect(applyDomainChanges(all).domains).toHaveLength(1);
  });
});

describe("day-end lock", () => {
  it("locks in the last hour only", () => {
    const g = { ...buildScenario("default", NOW), dayEndsAt: NOW + 59 * 60 * 1000 };
    expect(dayEndLocked(g, NOW)).toBe(true);
    expect(dayEndLocked({ ...g, dayEndsAt: NOW + 61 * 60 * 1000 }, NOW)).toBe(false);
  });
});
