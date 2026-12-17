import { describe, expect, it } from "vitest";
import { validateDetails } from "./details";

const ok = { realName: "Sung Jin", dateOfBirth: "1998-04-12", gender: "Male", weight: "72", height: "178" };
const today = new Date("2026-12-17");

describe("validateDetails", () => {
  it("accepts a complete, valid form", () => {
    expect(validateDetails(ok, today).valid).toBe(true);
  });
  it("is not valid while a field is empty, and shows no error for it", () => {
    const r = validateDetails({ ...ok, weight: "" }, today);
    expect(r.valid).toBe(false);
    expect(r.errors.weight).toBe("");
  });
  it("rejects bad names", () => {
    expect(validateDetails({ ...ok, realName: "J" }, today).errors.realName).toBe("INVALID NAME");
    expect(validateDetails({ ...ok, realName: "12345" }, today).errors.realName).toBe("INVALID NAME");
    expect(validateDetails({ ...ok, realName: "x".repeat(41) }, today).errors.realName).toBe("INVALID NAME");
  });
  it("rejects future and pre-1900 dates", () => {
    expect(validateDetails({ ...ok, dateOfBirth: "2027-01-01" }, today).errors.dateOfBirth).toBe("INVALID DATE");
    expect(validateDetails({ ...ok, dateOfBirth: "1899-12-31" }, today).errors.dateOfBirth).toBe("INVALID DATE");
  });
  it("checks weight and height ranges at the edges", () => {
    expect(validateDetails({ ...ok, weight: "19.9" }, today).errors.weight).toBe("INVALID WEIGHT");
    expect(validateDetails({ ...ok, weight: "20" }, today).errors.weight).toBe("");
    expect(validateDetails({ ...ok, weight: "400" }, today).errors.weight).toBe("");
    expect(validateDetails({ ...ok, weight: "401" }, today).errors.weight).toBe("INVALID WEIGHT");
    expect(validateDetails({ ...ok, height: "79" }, today).errors.height).toBe("INVALID HEIGHT");
    expect(validateDetails({ ...ok, height: "260" }, today).errors.height).toBe("");
    expect(validateDetails({ ...ok, height: "abc" }, today).errors.height).toBe("INVALID HEIGHT");
  });
});
