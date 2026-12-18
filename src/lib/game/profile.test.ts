import { describe, expect, it } from "vitest";
import { buildScenario } from "@/mocks/scenarios";
import { overallProgress } from "./levels";
import { addDomain, applyDomainChanges, cancelDomainChange, domainsAfterChanges, formatClock, scheduleDeleteDomain, setDomainWeight, updatePlayer, validateIdentity } from "./profile";

const g0 = () => buildScenario("default", 1_700_000_000_000);
const ok = { nickname: "Shoya", realName: "Alex Morgan", dateOfBirth: "1998-08-14", gender: "Male", weight: "72", height: "178" };

describe("domains", () => {
  it("adds a domain at level 1 with weight 5; duplicates and empty names are refused", () => {
    const r = addDomain(g0(), "  Social ");
    expect(r.state.domains.at(-1)).toMatchObject({ name: "Social", level: 1, xp: 0, weight: 5 });
    expect(addDomain(g0(), "fitness").error).toBeTruthy();
    expect(addDomain(g0(), "   ").error).toBeTruthy();
  });
  it("a weight change is scheduled for the day end, and weights stay 1 to 10", () => {
    const g = g0();
    const before = overallProgress(g.domains);
    const heavier = setDomainWeight(g, "d-cre", 10); // Creativity is the weakest domain
    expect(heavier.domains.find((d) => d.id === "d-cre")?.weight).toBe(3); // nothing changes yet
    expect(heavier.pendingDomainChanges).toEqual([{ domainId: "d-cre", kind: "weight", weight: 10 }]);
    const after = overallProgress(domainsAfterChanges(heavier));
    expect(after.level * 1000 + after.xp).toBeLessThan(before.level * 1000 + before.xp); // the preview
    expect(applyDomainChanges(heavier).domains.find((d) => d.id === "d-cre")?.weight).toBe(10);
    expect(setDomainWeight(g, "d-cre", 99).pendingDomainChanges[0].weight).toBe(10);
    expect(setDomainWeight(g, "d-cre", 0).pendingDomainChanges[0].weight).toBe(1);
  });
  it("choosing the current weight again, or cancelling, removes the scheduled change", () => {
    const g = setDomainWeight(g0(), "d-cre", 9);
    expect(setDomainWeight(g, "d-cre", 3).pendingDomainChanges).toEqual([]);
    expect(cancelDomainChange(g, "d-cre").pendingDomainChanges).toEqual([]);
  });
  it("deleting a domain is scheduled too, keeps at least one domain, and ignores weight changes meanwhile", () => {
    let g = scheduleDeleteDomain(g0(), "d-cre").state;
    expect(g.domains).toHaveLength(6);
    expect(g.pendingDomainChanges).toEqual([{ domainId: "d-cre", kind: "delete" }]);
    expect(setDomainWeight(g, "d-cre", 9)).toBe(g);
    for (const id of ["d-fit", "d-stu", "d-car", "d-fin"]) g = scheduleDeleteDomain(g, id).state;
    expect(scheduleDeleteDomain(g, "d-mnd").error).toMatch(/At least one/);
  });
  it("a new domain is added at once, at level 1 (it can pull the overall level down)", () => {
    const g = g0();
    const r = addDomain(g, "Social").state;
    expect(overallProgress(r.domains).level).toBeLessThan(overallProgress(g.domains).level + 1);
    expect(r.domains.at(-1)).toMatchObject({ level: 1, xp: 0 });
  });
});

describe("identity", () => {
  it("uses the onboarding ranges", () => {
    expect(validateIdentity(ok).valid).toBe(true);
    expect(validateIdentity({ ...ok, nickname: " " }).errors.nickname).toBeTruthy();
    expect(validateIdentity({ ...ok, weight: "5" }).errors.weight).toBeTruthy();
    expect(validateIdentity({ ...ok, height: "300" }).errors.height).toBeTruthy();
  });
  it("saves a valid profile and refuses an invalid one", () => {
    const r = updatePlayer(g0(), ok, { avatarId: "3" });
    expect(r.state.player).toMatchObject({ nickname: "Shoya", realName: "Alex Morgan", weightKg: 72, heightCm: 178, avatarId: "3" });
    expect(updatePlayer(g0(), { ...ok, nickname: "" }).error).toBeTruthy();
  });
});

describe("clock labels", () => {
  it("formats 24h times like the boards", () => {
    expect(formatClock("00:00")).toBe("12:00 AM");
    expect(formatClock("21:00")).toBe("9:00 PM");
    expect(formatClock("04:00")).toBe("4:00 AM");
  });
});
