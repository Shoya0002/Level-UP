/* Parity vectors: the same cases run through the TypeScript rules here and through the Python port
   (backend/tests/test_parity.py). Both sides must give identical results.

   Normal run (`npm test`): re-runs every case and checks it still matches backend/tests/vectors/parity.json.
   After an intended rules change:  npm run parity:write   (rewrites the file), then run `uv run pytest` in backend/.

   Day and date logic depends on the machine's timezone, so the file records it. If this machine is in a different
   zone, the check is skipped (Node on Windows ignores the TZ variable, so it can not be forced). */
import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { describe, expect, it } from "vitest";
import { buildScenario } from "@/mocks/scenarios";
import { endDay, dayEndLocked, nextDayEndAt, riskState } from "./day";
import { applyXp, levelProgress, mainFromDomains, mainProgress, mainShare, overallLevel, overallProgress } from "./levels";
import { buyPotion, consumePotion, createPotion, deletePotion, editPotion, findPotion, validPrice } from "./potions";
import { addDomain, applyDomainChanges, cancelDomainChange, deleteDomain, domainsAfterChanges, scheduleDeleteDomain, setDayEnd, setDomainWeight, updatePlayer, validateIdentity } from "./profile";
import { completeDaily, gainMain, gainXp, standingEvents } from "./quests";
import { eligibility, rankForLevel, rollChest } from "./ranks";
import { chestRangeFor, RANK_ORDER, SPECIAL_DURATIONS, specialXpFor, xpToNextLevel } from "./rules";
import { abandonSpecial, acceptSpecial, completeSpecial, createDaily, createSpecial, dailyRanks, editSpecial, expireSpecials, specialRanks } from "./special";
import type { GameState } from "./types";

const FILE = resolve(__dirname, "../../../backend/tests/vectors/parity.json");
const WRITE = process.env.WRITE_PARITY_VECTORS === "1";
const TZ = Intl.DateTimeFormat().resolvedOptions().timeZone;
const NOW = 1_700_000_000_000;
const DAY = 86_400_000;

/** JSON as it goes over the wire: drops undefined, so both languages compare the same thing. */
const wire = <T,>(v: T): T => JSON.parse(JSON.stringify(v));

/** A scenario with a short history, so the vector file stays small. `full` keeps all of it. */
function state(id: Parameters<typeof buildScenario>[0], full = false): GameState {
  const g = buildScenario(id, NOW);
  return full ? g : { ...g, days: g.days.slice(-2), xpLog: g.xpLog.slice(-4) };
}

const base = state("default");
const states: Record<string, GameState> = {
  default: base,
  defaultFull: state("default", true),
  red: state("red"),
  amber: state("amber"),
  cleared: state("cleared"),
  overdue: state("overdue"),
  level100: state("level100"),
  poor: state("poor"),
  emptyQuests: state("emptyQuests"),
  emptyMarket: state("emptyMarket"),
  fresh: state("fresh"),
  // three dailies pending, every domain exactly level 14: any penalty lowers the overall level
  redFailed: (() => { const g = state("red"); return { ...g, dailyQuests: g.dailyQuests.map((q) => ({ ...q, done: false })) }; })(),
  // every domain and the main level one XP short of level 15
  edge: { ...base, domains: base.domains.map((d) => ({ ...d, level: 14, xp: 225 })), main: { level: 14, xp: 225 } },
  // domains at the bottom of each rank band
  peasant: (() => { const d = base.domains.map((x, i) => ({ ...x, level: i === 0 ? 3 : 1, xp: 0 })); return { ...base, domains: d, main: mainFromDomains(d) }; })(),
  // a weight change and a deletion already scheduled
  scheduled: { ...base, pendingDomainChanges: [{ domainId: "d-fit", kind: "weight", weight: 2 }, { domainId: "d-cre", kind: "delete" }] },
  // a day-end time change is waiting
  nextDayEnd: { ...base, settings: { ...base.settings, nextDayEnd: "22:00" } },
  // a special quest runs out in the middle of a three-day gap
  gap: { ...base, specialQuests: base.specialQuests.map((q) => (q.id === "s1" ? { ...q, deadlineAt: base.dayEndsAt + DAY / 2 } : q)) },
  // a pending report is already queued
  queued: { ...base, pendingReports: [{ kind: "failed", endedAt: NOW - DAY, rows: [], done: 0, total: 0, xpNet: 0, drachmae: 0, before: base.dayStart, after: base.dayStart, dayStake: 0 }] },
};

interface Case { name: string; fn: string; state?: string; args: unknown[]; tz?: boolean }

const potionInput = { name: "Long bath", rank: "D", price: 150, category: "Rest", rule: "Use anytime." };
const identity = { nickname: "Shoya", realName: "Alex Morgan", dateOfBirth: "1998-08-14", gender: "Male", weight: "72", height: "178" };

const cases: Case[] = [];
const add = (fn: string, args: unknown[], st?: string, name?: string, tz = false) => cases.push({ name: name ?? `${fn}${st ? ` [${st}]` : ""} ${JSON.stringify(args).slice(0, 60)}`, fn, state: st, args, tz });

// rules and levels (no state)
for (let l = 0; l <= 101; l++) add("xpToNextLevel", [l]);
for (const r of RANK_ORDER) for (const d of SPECIAL_DURATIONS) { add("specialXpFor", [r, d]); add("chestRangeFor", [r, d]); }
for (let l = 1; l <= 100; l++) add("rankForLevel", [l]);
for (const r of RANK_ORDER) add("eligibility", [r]);
for (const [domain, delta] of [
  [{ level: 14, xp: 100 }, 25], [{ level: 14, xp: 210 }, 25], [{ level: 1, xp: 0 }, 93], [{ level: 15, xp: 10 }, -25],
  [{ level: 1, xp: 5 }, -500], [{ level: 100, xp: 0 }, 9999], [{ level: 99, xp: 32000 }, 500], [{ level: 50, xp: 0 }, -100000], [{ level: 3, xp: 60 }, 0],
] as const) add("applyXp", [domain, delta]);
for (const doms of [
  [], [{ level: 10, weight: 1 }, { level: 20, weight: 3 }], [{ level: 100, weight: 10 }], [{ level: 6, weight: 5, xp: 0 }, { level: 18, weight: 5, xp: 0 }],
  [{ level: 14, weight: 8, xp: 70 }, { level: 17, weight: 9, xp: 20 }, { level: 18, weight: 7, xp: 130 }, { level: 9, weight: 5, xp: 40 }],
  [{ level: 99, weight: 3, xp: 32009 }, { level: 100, weight: 2, xp: 0 }], [{ level: 14, weight: 7, xp: 113 }, { level: 15, weight: 4, xp: 120 }], [{ level: 1, weight: 1, xp: 38 }],
  [{ level: 13, weight: 11, xp: 5 }, { level: 7, weight: 0, xp: 9 }],
]) { add("overallProgress", [doms]); add("overallLevel", [doms]); }
for (const d of [{ level: 14, xp: 113 }, { level: 100, xp: 0 }, { level: 1, xp: 0 }]) add("levelProgress", [d]);
for (const r of RANK_ORDER) for (const d of SPECIAL_DURATIONS) for (const rand of [0, 0.5, 0.999999]) add("rollChest", [r, d, rand]);
for (const r of RANK_ORDER) for (const p of [0, 19, 20, 60, 61, 150, 151, 2000, 5000, 5001, 1.5, -3]) add("validPrice", [p, r]);

// quests
for (const [id, delta] of [["d-fit", 50], ["d-cre", 50], ["d-fit", -50], ["d-stu", -5000], ["nope", 10], ["d-car", 100000]] as const) add("gainXp", [id, delta], "default", `gainXp ${id} ${delta}`);
add("standingEvents", [states.red.main, gainMain(states.red.main, states.red.domains, "d-fit", -50), 50], undefined, "standingEvents level down");
add("standingEvents", [states.edge.main, gainMain(states.edge.main, states.edge.domains, "d-fit", 50)], undefined, "standingEvents level up");
add("standingEvents", [states.peasant.main, states.edge.main], undefined, "standingEvents rank up");
add("standingEvents", [states.edge.main, states.peasant.main, 99], undefined, "standingEvents rank down");
for (const [id, delta] of [["d-fit", 50], ["d-cre", 50], ["d-fin", 30], ["d-fit", -50], ["d-cre", -7], ["d-stu", 1], ["d-stu", 0], ["nope", 10], ["d-car", 100000]] as const) {
  add("mainShare", [id, delta], "default", `mainShare ${id} ${delta}`);
  add("gainMain", [id, delta], "default", `gainMain ${id} ${delta}`);
}
for (const doms of [[{ id: "a", weight: 5 }, { id: "b", weight: 5 }], [{ id: "a", weight: 1 }, { id: "b", weight: 10 }, { id: "c", weight: 4 }], [{ id: "a", weight: 3 }, { id: "b", weight: 0 }, { id: "c", weight: 11 }], [{ id: "a", weight: 7 }]]) {
  for (const delta of [30, -30, 15, 1, 7000]) add("mainShareList", [doms, "a", delta]);
}
for (const m of [{ level: 14, xp: 113 }, { level: 100, xp: 5 }, { level: 1, xp: 0 }]) add("mainProgress", [m]);
for (const id of ["q1", "q2", "q3", "q4", "nope"]) add("completeDaily", [id, NOW], "default", `completeDaily ${id}`);
add("completeDaily", ["q1", NOW], "edge", "completeDaily level up");
add("completeDaily", ["q1", NOW], "level100", "completeDaily at level 100");
add("completeDaily", ["q1", NOW], "peasant", "completeDaily from level 1");

// daily and special quests
for (const st of ["default", "peasant", "level100"]) for (const dom of ["d-fit", "d-car", "d-cre", "nope", ""]) { add("specialRanks", [dom], st); add("dailyRanks", [dom], st); }
for (const [name, input, st] of [
  ["ok", { name: "  Meditate  ", domainId: "d-mnd", rank: "E" }, "default"],
  ["short name", { name: "a", domainId: "d-fit", rank: "E" }, "default"],
  ["rank B", { name: "Big one", domainId: "d-fit", rank: "B" }, "default"],
  ["no domain", { name: "Big one", domainId: "nope", rank: "C" }, "default"],
  ["locked C", { name: "Doodle daily", domainId: "d-cre", rank: "C" }, "peasant"],
  ["challenge D", { name: "Doodle daily", domainId: "d-cre", rank: "D" }, "peasant"],
] as const) add("createDaily", [input], st, `createDaily ${name}`);
for (const [name, input, st] of [
  ["ok", { name: "Read a book", domainId: "d-stu", rank: "D", days: 7 }, "default"],
  ["with note", { name: "Ship it", domainId: "d-car", rank: "B", days: 14, note: "  with a note " }, "default"],
  ["locked B", { name: "Too big", domainId: "d-fit", rank: "B", days: 7 }, "default"],
  ["60 days", { name: "Too long", domainId: "d-fit", rank: "D", days: 60 }, "default"],
  ["short", { name: "x", domainId: "d-fit", rank: "D", days: 7 }, "default"],
  ["no domain", { name: "Anywhere", domainId: "", rank: "E", days: 1 }, "default"],
  ["30 days S", { name: "Legend", domainId: "d-car", rank: "S", days: 30 }, "level100"],
] as const) add("createSpecial", [input], st, `createSpecial ${name}`);
add("acceptSpecial", ["s3", NOW], "default", "acceptSpecial inactive");
add("acceptSpecial", ["s1", NOW], "default", "acceptSpecial already active");
add("acceptSpecial", ["nope", NOW], "default", "acceptSpecial unknown");
add("abandonSpecial", ["s2", NOW], "default", "abandonSpecial penalty");
add("abandonSpecial", ["s3", NOW], "default", "abandonSpecial inactive");
add("abandonSpecial", ["x", NOW], "redRisky", "abandonSpecial level down");
add("expireSpecials", [NOW + 2 * 3600_000], "default", "expireSpecials one overdue");
add("expireSpecials", [NOW + 40 * DAY], "default", "expireSpecials all");
add("expireSpecials", [NOW], "default", "expireSpecials none");
add("completeSpecial", ["s2", NOW, 0], "default", "completeSpecial lowest roll");
add("completeSpecial", ["s2", NOW, 0.999999], "default", "completeSpecial highest roll");
add("completeSpecial", ["s1", NOW + DAY, 0.5], "default", "completeSpecial past deadline");
add("completeSpecial", ["s3", NOW, 0.5], "default", "completeSpecial inactive");
add("editSpecial", ["s3", { name: " Save 5,000 ", domainId: "d-fin", rank: "D", days: 14 }], "default", "editSpecial raise rank");
add("editSpecial", ["s3", { name: "Save", domainId: "d-fin", rank: "E", days: 7 }], "default", "editSpecial same rank");
add("editSpecial", ["s1", { name: "Nope", domainId: "d-car", rank: "C", days: 14 }], "default", "editSpecial active");
add("editSpecial", ["s2", { name: "Nope", domainId: "d-car", rank: "C", days: 14 }], "default", "editSpecial inactive but rank locked");

// potions
for (const [name, input, st] of [
  ["ok", potionInput, "default"], ["top of band", { ...potionInput, price: 150 }, "default"], ["over band", { ...potionInput, price: 151 }, "default"],
  ["E too dear", { ...potionInput, rank: "E", price: 150 }, "default"], ["S ok", { ...potionInput, rank: "S", price: 2000 }, "default"],
  ["bad category", { ...potionInput, category: "Nope" }, "default"], ["blank rule", { ...potionInput, rule: " " }, "default"], ["short name", { ...potionInput, name: "A" }, "default"],
  ["long rule", { ...potionInput, rule: "x".repeat(80) }, "default"],
] as const) add("createPotion", [input], st, `createPotion ${name}`);
add("editPotion", ["p7", { ...potionInput, name: "Tea break", price: 90 }], "default", "editPotion ok");
add("editPotion", ["nope", potionInput], "default", "editPotion unknown");
add("editPotion", ["p7", { ...potionInput, price: 5000 }], "default", "editPotion over band");
for (const id of ["p7", "p1", "nope"]) { add("deletePotion", [id], "default", `deletePotion ${id}`); add("findPotion", [id], "default", `findPotion ${id}`); }
add("findPotion", ["p7"], "retiredP7", "findPotion retired");
for (const id of ["p7", "p9", "p2", "nope"]) add("buyPotion", [id], "default", `buyPotion ${id}`);
add("buyPotion", ["p9"], "poor", "buyPotion low balance");
add("buyPotion", ["p2"], "poor", "buyPotion too dear");
for (const id of ["p3", "p9", "p1", "nope"]) add("consumePotion", [id], "default", `consumePotion ${id}`);
add("consumePotion", ["p7"], "retiredP7", "consumePotion retired");

// profile
add("addDomain", ["  Social "], "default", "addDomain ok");
add("addDomain", ["fitness"], "default", "addDomain duplicate");
add("addDomain", ["   "], "default", "addDomain blank");
add("addDomain", ["A very very long domain name"], "default", "addDomain long");
for (const [id, w] of [["d-fit", 1], ["d-fit", 8], ["d-fit", 99], ["d-fit", 0], ["d-fit", 4.6], ["nope", 5]] as const) add("setDomainWeight", [id, w], "default", `setDomainWeight ${id} ${w}`);
add("setDomainWeight", ["d-cre", 9], "scheduled", "setDomainWeight on a domain being deleted");
add("setDomainWeight", ["d-fit", 8], "scheduled", "setDomainWeight back to current cancels");
add("scheduleDeleteDomain", ["d-cre"], "default", "scheduleDeleteDomain ok");
add("scheduleDeleteDomain", ["nope"], "default", "scheduleDeleteDomain unknown");
add("scheduleDeleteDomain", ["d-fin"], "oneLeft", "scheduleDeleteDomain last domain");
add("cancelDomainChange", ["d-fit"], "scheduled", "cancelDomainChange");
add("applyDomainChanges", [], "scheduled", "applyDomainChanges");
add("applyDomainChanges", [], "allDelete", "applyDomainChanges keeps one domain");
add("domainsAfterChanges", [], "scheduled", "domainsAfterChanges");
add("deleteDomain", ["d-car"], "defaultFull", "deleteDomain wipes history");
add("deleteDomain", ["d-fit"], "oneLeft", "deleteDomain last domain");
for (const i of [identity, { ...identity, nickname: " " }, { ...identity, weight: "5" }, { ...identity, height: "300" }, { ...identity, weight: "72kg", height: "1e2" }, { ...identity, weight: "abc" }, { ...identity, realName: "" }]) add("validateIdentity", [i]);
add("updatePlayer", [identity, { avatarId: "3" }], "default", "updatePlayer ok");
add("updatePlayer", [{ ...identity, nickname: "A nickname that is far too long" }], "default", "updatePlayer long nickname");
add("updatePlayer", [{ ...identity, nickname: "" }], "default", "updatePlayer invalid");
for (const [hhmm, now] of [["22:00", NOW], ["00:00", NOW], ["07:15", NOW], ["22:00", NOW + 6 * 3600_000]] as const) add("setDayEnd", [hhmm, now], "default", `setDayEnd ${hhmm} at +${(now - NOW) / 3600_000}h`);
add("setDayEnd", ["00:00", NOW], "nextDayEnd", "setDayEnd back to current clears");

// the day
for (const st of ["default", "amber", "red", "redFailed", "cleared", "emptyQuests"]) { add("riskState", [NOW], st); }
add("riskState", [NOW + 5 * 3600_000], "default", "riskState inside the window");
add("riskState", [NOW], "padded", "riskState cushion stays amber");
add("dayEndLocked", [NOW], "default"); add("dayEndLocked", [NOW + 6 * 3600_000], "default");
for (const [after, hhmm] of [[NOW, "00:00"], [NOW, "22:00"], [NOW, "04:00"], [NOW, "21:00"], [NOW + 5 * 3600_000, "23:00"], [1_711_927_200_000, "02:00"]] as const) add("nextDayEndAt", [after, hhmm], undefined, `nextDayEndAt ${after} ${hhmm}`, true);
for (const st of ["default", "red", "redFailed", "cleared", "emptyQuests", "level100", "scheduled", "nextDayEnd", "queued", "fresh", "overdue", "defaultFull"]) add("endDay", [], st, `endDay ${st}`, true);
add("endDay", [], "sched-demotion", "endDay scheduled reweight can not hide a demotion", true);
// catch-up: several day ends in a row (the TS reference is the same two steps the server repeats)
for (const [st, days] of [["default", 0], ["default", 1], ["default", 3], ["red", 5], ["gap", 3], ["scheduled", 2], ["nextDayEnd", 2], ["level100", 4], ["emptyQuests", 3], ["newPlayer", 3]] as const) {
  add("catchUp", [days === 0 ? NOW : base.dayEndsAt + (days - 1) * DAY + 3600_000], st, `catchUp ${st} ${days} day end(s)`, true);
}

// extra states referenced above
states.retiredP7 = { ...base, potions: base.potions.filter((p) => p.id !== "p7"), retired: base.potions.filter((p) => p.id === "p7") };
states.oneLeft = { ...base, domains: [base.domains[3]], dailyQuests: [], specialQuests: [] };
states.allDelete = { ...base, pendingDomainChanges: base.domains.map((d) => ({ domainId: d.id, kind: "delete" as const })) };
states.padded = { ...states.red, main: { level: 14, xp: 200 } };
states["sched-demotion"] = { ...states.redFailed, pendingDomainChanges: [{ domainId: "d-car", kind: "weight", weight: 10 }, { domainId: "d-cre", kind: "delete" }] };
states.newPlayer = buildScenario("newPlayer", NOW);
// every domain level 14 with 0 XP and a 500 XP rank C special running: failing it drops the overall level
states.redRisky = { ...states.red, specialQuests: [{ id: "x", name: "Risky", domainId: "d-fit", rank: "C", status: "active", durationDays: 1, deadlineAt: NOW + 1000 }] };

/** The TypeScript rules, by the names the vector file uses. `g` is the state the case names (if any). */
function run(c: Case): unknown {
  const g = c.state ? states[c.state] : undefined;
  const a = c.args as never[];
  const G = g as GameState;
  switch (c.fn) {
    case "xpToNextLevel": return xpToNextLevel(a[0]);
    case "specialXpFor": return specialXpFor(a[0], a[1]);
    case "chestRangeFor": return chestRangeFor(a[0], a[1]);
    case "rankForLevel": return rankForLevel(a[0]);
    case "eligibility": return eligibility(a[0]);
    case "applyXp": return applyXp(a[0], a[1]);
    case "overallProgress": return overallProgress(a[0]);
    case "overallLevel": return overallLevel(a[0]);
    case "levelProgress": return levelProgress(a[0]);
    case "rollChest": { const r = a[2] as number; return rollChest(a[0], a[1], () => r); }
    case "validPrice": return validPrice(a[0], a[1]);
    case "gainXp": return gainXp(G.domains, a[0], a[1]);
    case "standingEvents": return standingEvents(a[0], a[1], a[2]);
    case "mainShare": return mainShare(G.domains, a[0], a[1]);
    case "mainShareList": return mainShare(a[0], a[1], a[2]);
    case "gainMain": return gainMain(G.main, G.domains, a[0], a[1]);
    case "mainProgress": return mainProgress(a[0]);
    case "completeDaily": return completeDaily(G, a[0], a[1]);
    case "specialRanks": return specialRanks(G, a[0]);
    case "dailyRanks": return dailyRanks(G, a[0]);
    case "createDaily": return createDaily(G, a[0]);
    case "createSpecial": return createSpecial(G, a[0]);
    case "acceptSpecial": return acceptSpecial(G, a[0], a[1]);
    case "abandonSpecial": return abandonSpecial(G, a[0], a[1]);
    case "expireSpecials": return expireSpecials(G, a[0]);
    case "completeSpecial": { const r = a[2] as number; return completeSpecial(G, a[0], a[1], () => r); }
    case "editSpecial": return editSpecial(G, a[0], a[1]);
    case "createPotion": return createPotion(G, a[0]);
    case "editPotion": return editPotion(G, a[0], a[1]);
    case "deletePotion": return deletePotion(G, a[0]);
    case "findPotion": return findPotion(G, a[0]) ?? null;
    case "buyPotion": return buyPotion(G, a[0]);
    case "consumePotion": return consumePotion(G, a[0]);
    case "addDomain": return addDomain(G, a[0]);
    case "setDomainWeight": return setDomainWeight(G, a[0], a[1]);
    case "scheduleDeleteDomain": return scheduleDeleteDomain(G, a[0]);
    case "cancelDomainChange": return cancelDomainChange(G, a[0]);
    case "applyDomainChanges": return applyDomainChanges(G);
    case "domainsAfterChanges": return domainsAfterChanges(G);
    case "deleteDomain": return deleteDomain(G, a[0]);
    case "validateIdentity": return validateIdentity(a[0]);
    case "updatePlayer": return updatePlayer(G, a[0], a[1]);
    case "setDayEnd": return setDayEnd(G, a[0], a[1]);
    case "riskState": return riskState(G, a[0]);
    case "dayEndLocked": return dayEndLocked(G, a[0]);
    case "nextDayEndAt": return nextDayEndAt(a[0], a[1]);
    case "endDay": return endDay(G);
    case "catchUp": return catchUpReference(G, a[0] as number);
  }
  throw new Error(`unknown vector function ${c.fn}`);
}

/** What the server's catch_up does, written with the browser's own functions: expire, end the day, repeat. */
function catchUpReference(g0: GameState, now: number) {
  let g = g0;
  const events: unknown[] = [];
  let daysEnded = 0;
  while (g.onboarded && g.dayEndsAt <= now && daysEnded < 3660) {
    const e = expireSpecials(g, g.dayEndsAt);
    events.push(...e.events);
    const d = endDay(e.state);
    events.push(...d.events);
    g = d.state;
    daysEnded++;
  }
  if (g.onboarded) {
    const e = expireSpecials(g, now);
    events.push(...e.events);
    g = e.state;
  }
  return { state: g, events, daysEnded };
}

const results = () => cases.map((c) => ({ ...c, expected: wire(run(c)) }));

describe("parity vectors (TypeScript <-> Python)", () => {
  it("writes or matches backend/tests/vectors/parity.json", () => {
    const out = results();
    if (WRITE) {
      mkdirSync(dirname(FILE), { recursive: true });
      writeFileSync(FILE, JSON.stringify({ tz: TZ, now: NOW, states: wire(states), cases: out }) + "\n");
      console.log(`wrote ${out.length} parity cases (timezone ${TZ})`);
      return;
    }
    expect(existsSync(FILE), "backend/tests/vectors/parity.json is missing: run npm run parity:write").toBe(true);
    const saved = JSON.parse(readFileSync(FILE, "utf8"));
    if (saved.tz !== TZ) {
      console.warn(`parity check skipped: the vectors were made in ${saved.tz}, this machine is in ${TZ}`);
      return;
    }
    expect(saved.states).toEqual(wire(states));
    expect(saved.cases.length).toBe(out.length);
    for (let i = 0; i < out.length; i++) {
      expect(wire(saved.cases[i].expected), out[i].name).toEqual(out[i].expected);
    }
  });
});
