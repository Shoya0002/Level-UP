import type { ActionResult } from "./quests";
import { POTION_CATEGORIES, POTION_PRICE_BAND, RANK_ORDER, type RankId } from "./rules";
import type { GameState, Potion } from "./types";

export const MIN_POTION_NAME = 2;
export const MAX_POTION_NAME = 30;
export const MAX_POTION_RULE = 60;

export interface PotionInput { name: string; rank: RankId; price: number; category: string; rule: string }
export interface PotionResult { state: GameState; potion?: Potion; error?: string }

const nextId = (ids: string[]): string => {
  let n = ids.length + 1;
  while (ids.includes(`p${n}`)) n++;
  return `p${n}`;
};

/** Whole-number price inside the rank's band (E 20-60 ... S 2,000-5,000). */
export const validPrice = (n: number, rank: RankId): boolean => {
  const [lo, hi] = POTION_PRICE_BAND[rank];
  return Number.isInteger(n) && n >= lo && n <= hi;
};

function check(input: PotionInput): string | null {
  if (input.name.trim().length < MIN_POTION_NAME) return "Name is too short";
  if (!RANK_ORDER.includes(input.rank)) return "Choose a rank";
  if (!validPrice(input.price, input.rank)) return "Cost is outside the band for this rank";
  if (!POTION_CATEGORIES.includes(input.category)) return "Choose a category";
  if (input.rule.trim().length < 2) return "Add a usage rule";
  return null;
}

/** Creating a potion is free. Every rank is open (no rank gating). */
export function createPotion(g: GameState, input: PotionInput): PotionResult {
  const error = check(input);
  if (error) return { state: g, error };
  const rule = input.rule.trim().slice(0, MAX_POTION_RULE);
  const potion: Potion = { id: nextId(g.potions.map((p) => p.id)), name: input.name.trim().slice(0, MAX_POTION_NAME), rank: input.rank, category: input.category, effect: rule, rule, price: input.price };
  return { state: { ...g, potions: [...g.potions, potion] }, potion };
}

/** Edit a listed potion. Copies already owned keep working (they are the same potion). */
export function editPotion(g: GameState, id: string, input: PotionInput): PotionResult {
  const old = g.potions.find((p) => p.id === id);
  if (!old) return { state: g, error: "Potion not found" };
  const error = check(input);
  if (error) return { state: g, error };
  const rule = input.rule.trim().slice(0, MAX_POTION_RULE);
  const potion: Potion = { ...old, name: input.name.trim().slice(0, MAX_POTION_NAME), rank: input.rank, category: input.category, effect: rule, rule, price: input.price };
  return { state: { ...g, potions: g.potions.map((p) => (p.id === id ? potion : p)) }, potion };
}

/** Remove a listing. Copies the player already owns stay in the Inventory. */
export function deletePotion(g: GameState, id: string): GameState {
  const p = g.potions.find((x) => x.id === id);
  if (!p) return g;
  const keep = (g.inventory[id] ?? 0) > 0 && !g.retired.some((x) => x.id === id);
  return { ...g, potions: g.potions.filter((x) => x.id !== id), retired: keep ? [...g.retired, p] : g.retired };
}

/** A potion by id, whether it is still listed or was removed from the market after buying. */
export const findPotion = (g: GameState, id: string): Potion | undefined => g.potions.find((p) => p.id === id) ?? g.retired.find((p) => p.id === id);

export const canAfford = (g: GameState, p: Potion): boolean => g.drachmae >= p.price;

/** Buy one potion: Drachmae down, Inventory up by one. The listing stays so it can be bought again. */
export function buyPotion(g: GameState, id: string): ActionResult {
  const p = g.potions.find((x) => x.id === id);
  if (!p || !canAfford(g, p)) return { state: g, events: [] };
  return {
    state: { ...g, drachmae: g.drachmae - p.price, inventory: { ...g.inventory, [id]: (g.inventory[id] ?? 0) + 1 } },
    events: [{ type: "purchase", name: p.name, rank: p.rank, category: p.category, rule: p.rule, cost: p.price, balFrom: g.drachmae, balTo: g.drachmae - p.price }],
  };
}

/** Use one potion: it is consumed at once. */
export function consumePotion(g: GameState, id: string): ActionResult {
  const potion = findPotion(g, id);
  if (!potion) return { state: g, events: [] };
  const q = g.inventory[potion.id] ?? 0;
  if (q < 1) return { state: g, events: [] };
  return {
    state: { ...g, inventory: { ...g.inventory, [potion.id]: q - 1 } },
    events: [{ type: "potionUse", name: potion.name, rank: potion.rank, category: potion.category, rule: potion.rule, qFrom: q, qTo: q - 1 }],
  };
}
