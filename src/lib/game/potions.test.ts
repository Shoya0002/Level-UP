import { describe, expect, it } from "vitest";
import { buildScenario } from "@/mocks/scenarios";
import { buyPotion, createPotion, deletePotion, editPotion, findPotion, consumePotion, validPrice } from "./potions";
import { POTION_PRICE_BAND, RANK_ORDER } from "./rules";

const g0 = () => buildScenario("default", 1_700_000_000_000);
const input = { name: "Long bath", rank: "D" as const, price: 150, category: "Rest", rule: "Use anytime." }; // 150 is the top of the D band

describe("create and edit", () => {
  it("is free, listed at once, and every rank is open", () => {
    const g = g0();
    for (const rank of ["S", "A", "B", "C", "D", "E"] as const) {
      expect(createPotion(g, { ...input, rank, price: POTION_PRICE_BAND[rank][0] }).error).toBeUndefined();
    }
    const r = createPotion(g, input);
    expect(r.state.potions).toHaveLength(g.potions.length + 1);
    expect(r.state.drachmae).toBe(g.drachmae);
    expect(r.potion).toMatchObject({ name: "Long bath", price: 150, effect: "Use anytime." });
  });
  it("keeps the price inside the rank's band (whole numbers) and the name to 2+ letters", () => {
    for (const rank of RANK_ORDER) {
      const [lo, hi] = POTION_PRICE_BAND[rank];
      expect([lo - 1, hi + 1, lo + 0.5, 0, -3].map((n) => validPrice(n, rank))).toEqual([false, false, false, false, false]);
      expect([lo, hi].map((n) => validPrice(n, rank))).toEqual([true, true]);
    }
    expect(createPotion(g0(), { ...input, price: 151 }).error).toBeTruthy(); // one over the D band
    expect(createPotion(g0(), { ...input, rank: "E", price: 150 }).error).toBeTruthy(); // fine for D, far too much for E
    expect(createPotion(g0(), { ...input, name: "A" }).error).toBeTruthy();
    expect(createPotion(g0(), { ...input, category: "Nope" }).error).toBeTruthy();
    expect(createPotion(g0(), { ...input, rule: " " }).error).toBeTruthy();
  });
  it("edits a listing in place", () => {
    const r = editPotion(g0(), "p7", { ...input, name: "Tea break", price: 90 });
    expect(r.state.potions.find((p) => p.id === "p7")).toMatchObject({ name: "Tea break", price: 90 });
    expect(editPotion(g0(), "nope", input).error).toBeTruthy();
  });
});

describe("buy", () => {
  it("takes the price, adds one to the inventory, keeps the listing, and reports the balance change", () => {
    const g = g0();
    const r = buyPotion(g, "p7"); // Coffee break, 120, already owns 2
    expect(r.state.drachmae).toBe(g.drachmae - 120);
    expect(r.state.inventory.p7).toBe(3);
    expect(r.state.potions.some((p) => p.id === "p7")).toBe(true);
    expect(r.events[0]).toMatchObject({ type: "purchase", cost: 120, balFrom: 1240, balTo: 1120 });
  });
  it("refuses when the player can not afford it", () => {
    const g = buildScenario("poor", 1_700_000_000_000); // 90 Drachmae
    const r = buyPotion(g, "p2");
    expect(r.state).toBe(g);
    expect(r.events).toEqual([]);
    expect(buyPotion(g, "p9").state.drachmae).toBe(30); // Nap costs 60
  });
  it("can buy exactly what it costs", () => {
    const g = { ...g0(), drachmae: 60 };
    expect(buyPotion(g, "p9").state.drachmae).toBe(0);
  });
});

describe("use", () => {
  it("consumes one at once and goes down to zero, never below", () => {
    let g = g0(); // p3 owned x1
    const r = consumePotion(g, "p3");
    expect(r.state.inventory.p3).toBe(0);
    expect(r.events[0]).toMatchObject({ type: "potionUse", qFrom: 1, qTo: 0 });
    g = r.state;
    expect(consumePotion(g, "p3").events).toEqual([]);
    expect(g.inventory.p3).toBe(0);
  });
});

describe("removing a listing", () => {
  it("keeps owned copies usable", () => {
    const g = deletePotion(g0(), "p7"); // owns 2
    expect(g.potions.some((p) => p.id === "p7")).toBe(false);
    expect(findPotion(g, "p7")?.name).toBe("Coffee break");
    expect(consumePotion(g, "p7").state.inventory.p7).toBe(1);
  });
  it("does not keep a copy of one nobody owns", () => {
    const g = deletePotion(g0(), "p1");
    expect(g.retired).toEqual([]);
  });
});
