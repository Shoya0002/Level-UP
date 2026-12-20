import type { GameEvent } from "@/lib/game/events";
import type { GameState } from "@/lib/game/types";
import { supabase } from "@/lib/supabase";
import type { Action, Draft, GameRepository, Result } from "./repository";

const BASE = (process.env.NEXT_PUBLIC_API_URL ?? "").replace(/\/+$/, "");

export interface Reply {
  status: number;
  /** parsed JSON body, when there is one */
  body: unknown;
  /** the request never reached the server */
  offline?: boolean;
  headers?: Headers;
  text?: string;
}

const timezone = () => Intl.DateTimeFormat().resolvedOptions().timeZone;

async function token(): Promise<string | null> {
  const { data } = await supabase().auth.getSession();
  return data.session?.access_token ?? null;
}

export async function send(method: string, path: string, body?: unknown, retry = true): Promise<Reply> {
  const t = await token();
  if (!t) return { status: 401, body: { detail: "Not signed in" } };
  let res: Response;
  try {
    res = await fetch(`${BASE}${path}`, {
      method,
      cache: "no-store",
      headers: { Authorization: `Bearer ${t}`, "X-Timezone": timezone(), ...(body === undefined ? {} : { "Content-Type": "application/json" }) },
      body: body === undefined ? undefined : JSON.stringify(body),
    });
  } catch {
    return { status: 0, body: null, offline: true };
  }
  if (res.status === 401 && retry) {
    // The access token may just have expired: get a fresh one once.
    const { data } = await supabase().auth.refreshSession();
    if (data.session) return send(method, path, body, false);
  }
  const text = await res.text();
  let parsed: unknown = null;
  try { parsed = text ? JSON.parse(text) : null; } catch { /* not JSON (an error page) */ }
  return { status: res.status, body: parsed, headers: res.headers, text };
}

const detailOf = (r: Reply): string => {
  const d = (r.body as { detail?: unknown } | null)?.detail;
  return typeof d === "string" ? d : r.status >= 500 ? "The server had a problem. Try again in a moment." : "Something went wrong.";
};

/** One server answer as a Result: the new state and overlays, or an error with what it means for the screen. */
function toResult(r: Reply, current: GameState): Result {
  if (r.offline) return { state: current, events: [], error: "SYSTEM OFFLINE. Retrying…", offline: true };
  if (r.status === 401) return { state: current, events: [], error: "Your session ended. Sign in again.", signedOut: true };
  if (r.status >= 200 && r.status < 300) {
    const b = r.body as { state?: GameState; events?: GameEvent[] } | null;
    if (b?.state) return { state: b.state, events: b.events ?? [] };
  }
  // 404 / 409: what is on screen is out of date (another device changed it). 5xx and 422 are plain errors.
  return { state: current, events: [], error: detailOf(r), stale: r.status === 404 || r.status === 409 };
}

function path(a: Action, g: GameState): [string, string, unknown?] | null {
  switch (a.type) {
    case "completeDaily": return ["POST", `/dailies/${a.id}/complete`];
    case "addDaily": return ["POST", "/dailies", a.input];
    case "addSpecial": return ["POST", "/specials", a.input];
    case "editSpecial": return ["PATCH", `/specials/${a.id}`, a.input];
    case "acceptSpecial": return ["POST", `/specials/${a.id}/accept`];
    case "abandonSpecial": return ["POST", `/specials/${a.id}/abandon`];
    case "completeSpecial": return ["POST", `/specials/${a.id}/complete`];
    case "addPotion": return ["POST", "/potions", a.input];
    case "editPotion": return ["PATCH", `/potions/${a.id}`, a.input];
    case "deletePotion": return ["DELETE", `/potions/${a.id}`];
    case "buyPotion": return ["POST", `/potions/${a.id}/buy`];
    case "usePotion": return ["POST", `/potions/${a.id}/use`];
    case "addDomain": return ["POST", "/domains", { name: a.name }];
    case "setWeight": return ["PATCH", `/domains/${a.id}`, { weight: a.weight }];
    case "removeDomain": return ["DELETE", `/domains/${a.id}`];
    case "cancelDomainChange": return ["DELETE", `/domains/${a.id}/schedule`];
    case "setDayEnd": return ["PUT", "/settings/day-end", { dayEnd: a.hhmm }];
    case "setSettings": return ["PUT", "/settings", { questReminders: g.settings.questReminders, warnings: g.settings.warnings, ...a.patch }];
    case "equipTitle": return ["PUT", "/title", { key: a.key }];
    case "markGuideSeen": return ["POST", "/guide/seen"];
    case "ackReport": return ["POST", "/reports/ack", { endedAt: a.endedAt }];
    default: return null; // saveProfile (two calls), endDay / expireSpecials / markBackup (the server does these)
  }
}

const identityBody = (i: { nickname: string; realName: string; dateOfBirth: string; gender: string; weight: string; height: string }) => ({
  nickname: i.nickname,
  realName: i.realName,
  dateOfBirth: i.dateOfBirth,
  gender: i.gender,
  weightKg: parseFloat(i.weight),
  heightCm: parseFloat(i.height),
});

export const apiRepository: GameRepository = {
  kind: "api",

  async load() {
    const empty = {} as GameState;
    const r = await send("GET", "/state");
    return toResult(r, empty);
  },

  async act(a, g) {
    if (a.type === "saveProfile") {
      // A newly cropped photo is uploaded first, then the details are saved.
      if (a.avatar?.avatarId === "up" && a.avatar.avatarUrl?.startsWith("data:")) {
        const up = toResult(await send("POST", "/avatar", { image: a.avatar.avatarUrl }), g);
        if (up.error) return up;
      }
      const body = { ...identityBody(a.input), ...(a.avatar ? { avatarId: a.avatar.avatarId } : {}) };
      return toResult(await send("PATCH", "/profile", body), g);
    }
    const p = path(a, g);
    // Actions only the mock needs: the server already did them while loading the state.
    if (!p) return a.type === "markBackup" || a.type === "endDay" || a.type === "expireSpecials" ? this.load() : { state: g, events: [] };
    return toResult(await send(p[0], p[1], p[2]), g);
  },

  async onboard(d: Draft, g) {
    const body = {
      ...identityBody({ ...d, nickname: d.nickname.trim(), realName: d.realName.trim() }),
      avatarId: d.avatarId,
      ...(d.avatarId === "up" ? { avatarImage: d.uploadUrl } : {}),
      domains: d.domains.map((x) => ({ name: x.name, weight: x.weight })),
      timezone: timezone(),
    };
    return toResult(await send("POST", "/onboarding", body), g);
  },

  async backup() {
    const r = await send("GET", "/export");
    if (r.offline) return { error: "SYSTEM OFFLINE. Retrying…", offline: true };
    if (r.status !== 200 || !r.text) return { error: detailOf(r) };
    const m = /filename="([^"]+)"/.exec(r.headers?.get("Content-Disposition") ?? "");
    return { json: JSON.stringify(JSON.parse(r.text), null, 2), filename: m?.[1] ?? "levelup-backup.json" };
  },

  async deleteAccount() {
    const r = await send("DELETE", "/account", { confirm: "DELETE" });
    if (r.offline) return "SYSTEM OFFLINE. Try again when you are back online.";
    return r.status === 200 ? null : detailOf(r);
  },
};
