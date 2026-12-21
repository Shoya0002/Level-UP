import { describe, expect, it } from "vitest";
import { buildScenario } from "@/mocks/scenarios";
import { dateKey, dayStatus, summariseDay, summariseDomain } from "./history";
import { endDay, nextDayEndAt } from "./day";
import { completeDaily } from "./quests";
import { abandonSpecial, acceptSpecial, completeSpecial } from "./special";
import { buildBackup, deleteDomain, setDayEnd } from "./profile";

const NOW = 1_700_000_000_000;
const DAY = 86_400_000;
const g0 = () => buildScenario("default", NOW);

describe("sample history", () => {
  it("the default player has about 90 days of history, a new player has none", () => {
    const g = g0();
    expect(g.days.length).toBeGreaterThan(70);
    expect(g.xpLog.length).toBeGreaterThan(100);
    expect(g.rankHistory).toHaveLength(3);
    const n = buildScenario("newPlayer", NOW);
    expect([n.days.length, n.xpLog.length, n.rankHistory.length]).toEqual([0, 0, 0]);
  });
  it("past special quests are history, not listed work", () => {
    const past = g0().specialQuests.filter((q) => ["completed", "failed", "abandoned"].includes(q.status));
    expect(past.length).toBe(5);
    expect(past.every((q) => q.acceptedAt && q.endedAt)).toBe(true);
  });
});

describe("history is written by actions", () => {
  it("completing a daily quest logs the XP in its domain", () => {
    const g = g0();
    const r = completeDaily(g, "q1", NOW);
    const e = r.state.xpLog[r.state.xpLog.length - 1];
    expect(e).toMatchObject({ domainId: "d-fit", source: "daily", name: "Morning workout", amount: 50, at: NOW });
  });
  it("ending the day adds a day record and logs penalties for failed quests", () => {
    const g = g0();
    const r = endDay(g).state;
    const rec = r.days[r.days.length - 1];
    expect(r.days).toHaveLength(g.days.length + 1);
    expect(rec.date).toBe(dateKey(g.dayEndsAt - 1));
    expect(rec.quests.map((q) => q.done)).toEqual([false, false, false, true]);
    const pen = r.xpLog.filter((e) => e.source === "penalty" && e.at === g.dayEndsAt);
    expect(pen.map((e) => e.amount)).toEqual([-50, -30, -30]);
    expect(dayStatus(rec)).toBe("part");
    expect(summariseDay(rec)).toEqual({ completed: 1, failed: 3, net: 15 - 110, penalty: 110 });
  });
  it("an empty day writes no record", () => {
    const g = buildScenario("emptyQuests", NOW);
    expect(endDay(g).state.days).toHaveLength(g.days.length);
  });
  it("a rank change is written to the rank history", () => {
    // push the player over the D to E line (level 6 to 5) with a failed day on a level-6 player
    let g = g0();
    g = { ...g, domains: g.domains.map((d) => ({ ...d, level: 6, xp: 0 })), main: { level: 6, xp: 0 } };
    g = { ...g, dayStart: { level: 6, xp: 0, need: 102 } };
    const r = endDay(g).state;
    expect(r.rankHistory.at(-1)).toMatchObject({ kind: "down", from: "D", to: "E", at: g.dayEndsAt });
  });
  it("special quests record accepted and ended times and log their XP", () => {
    const g = acceptSpecial(g0(), "s3", NOW);
    expect(g.specialQuests.find((q) => q.id === "s3")?.acceptedAt).toBe(NOW);
    const done = completeSpecial(g, "s3", NOW + 1000, () => 0.5).state;
    const q = done.specialQuests.find((x) => x.id === "s3");
    expect(q).toMatchObject({ status: "completed", endedAt: NOW + 1000 });
    expect(done.xpLog.at(-1)).toMatchObject({ source: "special", amount: 130, domainId: "d-fin" }); // a 30-day rank E quest: 100 x 1.3
    const gone = abandonSpecial(g, "s3", NOW + 2000).state;
    expect(gone.specialQuests.find((x) => x.id === "s3")).toMatchObject({ status: "abandoned", endedAt: NOW + 2000 });
    expect(gone.xpLog.at(-1)).toMatchObject({ source: "penalty", amount: -130 });
  });
});

describe("domain summary", () => {
  it("adds up gained and lost XP of the last 30 days and gives a 30-day level line", () => {
    const g = g0();
    const s = summariseDomain(g, "d-fit", NOW);
    expect(s.gained).toBeGreaterThan(0);
    expect(s.series).toHaveLength(30);
    expect(s.series.every((v) => v >= 1)).toBe(true);
    expect(s.recent.length).toBeLessThanOrEqual(6);
    expect(s.recent.every((e) => e.amount > 0)).toBe(true);
  });
});

describe("deleting a domain", () => {
  it("wipes its quests, day records, XP history and special-quest log entries", () => {
    const g = g0();
    const r = deleteDomain(g, "d-car").state;
    expect(r.domains.some((d) => d.id === "d-car")).toBe(false);
    expect(r.dailyQuests.some((q) => q.domainId === "d-car")).toBe(false);
    expect(r.specialQuests.some((q) => q.domainId === "d-car")).toBe(false);
    expect(r.xpLog.some((e) => e.domainId === "d-car")).toBe(false);
    expect(r.days.every((d) => d.quests.every((q) => q.domainId !== "d-car"))).toBe(true);
    expect(r.days.length).toBe(g.days.length); // other quests still fill each day
  });
  it("the last domain can not be deleted", () => {
    let g = g0();
    g = { ...g, domains: [g.domains[0]] };
    expect(deleteDomain(g, g.domains[0].id).error).toBeTruthy();
  });
});

describe("day-end time", () => {
  it("is locked in the last hour of the day", () => {
    const g = { ...g0(), dayEndsAt: NOW + 30 * 60_000 };
    expect(setDayEnd(g, "22:00", NOW).error).toMatch(/Locked/);
  });
  it("starts with the next day, never moving today's deadline", () => {
    const g = g0();
    const r = setDayEnd(g, "22:00", NOW).state;
    expect(r.settings.nextDayEnd).toBe("22:00");
    expect(r.dayEndsAt).toBe(g.dayEndsAt);
    const after = endDay(r).state;
    expect(after.settings.dayEnd).toBe("22:00");
    expect(after.settings.nextDayEnd).toBeUndefined();
    const d = new Date(after.dayEndsAt);
    expect([d.getHours(), d.getMinutes()]).toEqual([22, 0]);
    expect(after.dayEndsAt - g.dayEndsAt).toBeGreaterThanOrEqual(12 * 3600_000);
  });
  it("picking the current time clears the change; a bad value is refused", () => {
    const g = g0();
    const a = setDayEnd(g, "22:00", NOW).state;
    expect(setDayEnd(a, "00:00", NOW).state.settings.nextDayEnd).toBeUndefined();
    expect(setDayEnd(g, "07:15", NOW).error).toBeTruthy();
  });
  it("a day never ends less than 12 hours after the last one", () => {
    const t = nextDayEndAt(NOW, "00:00");
    expect(t - NOW).toBeGreaterThanOrEqual(12 * 3600_000);
    expect(t - NOW).toBeLessThanOrEqual(DAY + 12 * 3600_000);
  });
});

describe("backup", () => {
  it("contains the whole session and nothing from the dev tools", () => {
    const b = buildBackup(g0(), NOW);
    expect(Object.keys(b).sort()).toEqual(["app", "dailyQuests", "domains", "drachmae", "exportedAt", "history", "inventory", "main", "pendingDomainChanges", "player", "potions", "retired", "settings", "specialQuests", "version"]);
    expect(Object.keys(b.history)).toEqual(["days", "xpLog", "rankHistory"]);
    expect(b.exportedAt).toBe(new Date(NOW).toISOString());
    expect(() => JSON.stringify(b)).not.toThrow();
  });
});

import { suggestionsFor } from "./suggest";
describe("SYSTEM SUGGESTS", () => {
  it("gives one to three hints for every domain", () => {
    const g = g0();
    for (const d of g.domains) {
      const s = suggestionsFor(g, d.id, NOW);
      expect(s.length).toBeGreaterThanOrEqual(1);
      expect(s.length).toBeLessThanOrEqual(3);
    }
  });
  it("points a domain without dailies to a rank E quest", () => {
    const g = g0();
    expect(suggestionsFor(g, "d-cre", NOW)[0]).toMatch(/no daily quests/);
  });
});
