import { endDay } from "@/lib/game/day";
import { dateKey } from "@/lib/game/history";
import { completeDaily } from "@/lib/game/quests";
import { consumePotion, buyPotion, createPotion, deletePotion, editPotion } from "@/lib/game/potions";
import { addDomain, buildBackup, cancelDomainChange, scheduleDeleteDomain, setDayEnd, setDomainWeight, updatePlayer } from "@/lib/game/profile";
import { abandonSpecial, acceptSpecial, completeSpecial, createDaily, createSpecial, editSpecial, expireSpecials } from "@/lib/game/special";
import type { GameEvent } from "@/lib/game/events";
import type { GameState } from "@/lib/game/types";
import { buildScenario } from "@/mocks/scenarios";
import type { Action, Draft, GameRepository, Result } from "./repository";

const ok = (state: GameState, events: GameEvent[] = []): Result => ({ state, events });
const fail = (state: GameState, error: string): Result => ({ state, events: [], error });

/** The rules, run in the browser. Used in development and by the browser tests (NEXT_PUBLIC_DATA=mock). */
function run(a: Action, g: GameState): Result {
  const now = Date.now();
  switch (a.type) {
    case "completeDaily": { const r = completeDaily(g, a.id); return ok(r.state, r.events); }
    case "addDaily": { const r = createDaily(g, a.input); return r.error ? fail(g, r.error) : ok(r.state); }
    case "addSpecial": { const r = createSpecial(g, a.input); return r.error ? fail(g, r.error) : ok(r.state); }
    case "editSpecial": { const r = editSpecial(g, a.id, a.input); return r.error ? fail(g, r.error) : ok(r.state); }
    case "acceptSpecial": return ok(acceptSpecial(g, a.id, now));
    case "abandonSpecial": { const r = abandonSpecial(g, a.id); return ok(r.state, r.events); }
    case "completeSpecial": { const r = completeSpecial(g, a.id, now); return ok(r.state, r.events); }
    case "expireSpecials": { const r = expireSpecials(g, now); return ok(r.state, r.events); }
    case "addPotion": { const r = createPotion(g, a.input); return r.error ? fail(g, r.error) : ok(r.state); }
    case "editPotion": { const r = editPotion(g, a.id, a.input); return r.error ? fail(g, r.error) : ok(r.state); }
    case "deletePotion": return ok(deletePotion(g, a.id));
    case "buyPotion": { const r = buyPotion(g, a.id); return ok(r.state, r.events); }
    case "usePotion": { const r = consumePotion(g, a.id); return ok(r.state, r.events); }
    case "saveProfile": { const r = updatePlayer(g, a.input, a.avatar); return r.error ? fail(g, r.error) : ok(r.state); }
    case "addDomain": { const r = addDomain(g, a.name); return r.error ? fail(g, r.error) : ok(r.state); }
    case "setWeight": return ok(setDomainWeight(g, a.id, a.weight));
    case "removeDomain": { const r = scheduleDeleteDomain(g, a.id); return r.error ? fail(g, r.error) : ok(r.state); }
    case "cancelDomainChange": return ok(cancelDomainChange(g, a.id));
    case "setDayEnd": { const r = setDayEnd(g, a.hhmm, now); return r.error ? fail(g, r.error) : ok(r.state); }
    case "setSettings": return ok({ ...g, settings: { ...g.settings, ...a.patch } });
    case "equipTitle": return a.key !== null && !g.titles.some((t) => t.key === a.key) ? fail(g, "You have not earned that title") : ok({ ...g, equippedTitle: a.key });
    case "markGuideSeen": return ok({ ...g, guideSeen: true });
    case "ackReport": return ok({ ...g, pendingReports: g.pendingReports.slice(1) });
    case "endDay": { const r = endDay(g); return ok(r.state, r.events); }
    case "markBackup": return ok({ ...g, settings: { ...g.settings, lastBackupAt: now } });
  }
}

function onboard(d: Draft, g: GameState): Result {
  return ok({
    ...g,
    onboarded: true,
    guideSeen: false,
    player: {
      ...g.player,
      nickname: d.nickname.trim(),
      realName: d.realName.trim(),
      dateOfBirth: d.dateOfBirth,
      gender: d.gender,
      weightKg: parseFloat(d.weight),
      heightCm: parseFloat(d.height),
      avatarId: d.avatarId,
      avatarUrl: d.avatarId === "up" ? d.uploadUrl : undefined,
    },
    domains: d.domains.map((x) => ({ id: x.id, name: x.name, weight: x.weight, level: 1, xp: 0 })),
    main: { level: 1, xp: 0 },
    dailyQuests: [],
    specialQuests: [],
    potions: [],
    retired: [],
    inventory: {},
    drachmae: 0,
    days: [],
    xpLog: [],
    rankHistory: [],
  });
}

export const mockRepository: GameRepository = {
  kind: "mock",
  async load(scenario = "default") {
    return ok(buildScenario(scenario));
  },
  async act(action, current) {
    return run(action, current);
  },
  async onboard(draft, current) {
    return onboard(draft, current);
  },
  async backup(current) {
    const t = Date.now();
    return { json: JSON.stringify(buildBackup(current, t), null, 2), filename: `levelup-backup-${dateKey(t)}.json` };
  },
  async deleteAccount() {
    return null;
  },
};
