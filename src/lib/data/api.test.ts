import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { buildScenario } from "@/mocks/scenarios";
import type { GameRepository } from "./repository";

const refreshSession = vi.fn();
let session: { access_token: string } | null = { access_token: "tok-1" };

vi.mock("@/lib/supabase", () => ({
  supabase: () => ({ auth: { getSession: async () => ({ data: { session } }), refreshSession } }),
}));

const fetchMock = vi.fn();
const json = (status: number, body: unknown, headers: Record<string, string> = {}) =>
  new Response(JSON.stringify(body), { status, headers: { "Content-Type": "application/json", ...headers } });

let api: GameRepository;
const g = buildScenario("default");
const next = { ...g, drachmae: g.drachmae + 6 };

beforeEach(async () => {
  vi.resetModules();
  vi.stubEnv("NEXT_PUBLIC_API_URL", "https://api.test/");
  vi.stubGlobal("fetch", fetchMock);
  fetchMock.mockReset();
  refreshSession.mockReset();
  session = { access_token: "tok-1" };
  api = (await import("./api")).apiRepository;
});
afterEach(() => { vi.unstubAllEnvs(); vi.unstubAllGlobals(); });

const call = (i = 0) => {
  const [url, init] = fetchMock.mock.calls[i] as [string, RequestInit & { headers: Record<string, string> }];
  return { url, method: init.method, headers: init.headers, body: init.body ? JSON.parse(String(init.body)) : undefined };
};

describe("api repository: requests", () => {
  it("sends the token and the browser's timezone, and returns the new state and the overlays", async () => {
    fetchMock.mockImplementation(async () => json(200, { state: next, events: [{ type: "levelUp", from: 1, to: 2, nextAt: 49 }] }));
    const r = await api.act({ type: "completeDaily", id: "q1" }, g);
    const c = call();
    expect(c.url).toBe("https://api.test/dailies/q1/complete");
    expect(c.method).toBe("POST");
    expect(c.headers.Authorization).toBe("Bearer tok-1");
    expect(c.headers["X-Timezone"]).toBe(Intl.DateTimeFormat().resolvedOptions().timeZone);
    expect(r.error).toBeUndefined();
    expect(r.state.drachmae).toBe(next.drachmae);
    expect(r.events).toHaveLength(1);
  });

  it.each([
    [{ type: "addDaily", input: { name: "Run", domainId: "d1", rank: "E" } }, "POST", "/dailies", { name: "Run", domainId: "d1", rank: "E" }],
    [{ type: "addSpecial", input: { name: "Run", domainId: "d1", rank: "E", days: 7 } }, "POST", "/specials", { name: "Run", domainId: "d1", rank: "E", days: 7 }],
    [{ type: "editSpecial", id: "s1", input: { name: "Run", domainId: "d1", rank: "E", days: 7 } }, "PATCH", "/specials/s1", { name: "Run", domainId: "d1", rank: "E", days: 7 }],
    [{ type: "acceptSpecial", id: "s1" }, "POST", "/specials/s1/accept", undefined],
    [{ type: "abandonSpecial", id: "s1" }, "POST", "/specials/s1/abandon", undefined],
    [{ type: "completeSpecial", id: "s1" }, "POST", "/specials/s1/complete", undefined],
    [{ type: "buyPotion", id: "p1" }, "POST", "/potions/p1/buy", undefined],
    [{ type: "usePotion", id: "p1" }, "POST", "/potions/p1/use", undefined],
    [{ type: "deletePotion", id: "p1" }, "DELETE", "/potions/p1", undefined],
    [{ type: "addDomain", name: "Social" }, "POST", "/domains", { name: "Social" }],
    [{ type: "setWeight", id: "d1", weight: 3 }, "PATCH", "/domains/d1", { weight: 3 }],
    [{ type: "removeDomain", id: "d1" }, "DELETE", "/domains/d1", undefined],
    [{ type: "cancelDomainChange", id: "d1" }, "DELETE", "/domains/d1/schedule", undefined],
    [{ type: "setDayEnd", hhmm: "22:00" }, "PUT", "/settings/day-end", { dayEnd: "22:00" }],
    [{ type: "ackReport", endedAt: 123 }, "POST", "/reports/ack", { endedAt: 123 }],
  ] as const)("%j goes to %s %s", async (action, method, path, body) => {
    fetchMock.mockImplementation(async () => json(200, { state: next, events: [] }));
    await api.act(action, g);
    const c = call();
    expect(c.method).toBe(method);
    expect(c.url).toBe(`https://api.test${path}`);
    expect(c.body).toEqual(body);
  });

  it("sends both notification switches when one changes", async () => {
    fetchMock.mockImplementation(async () => json(200, { state: next, events: [] }));
    await api.act({ type: "setSettings", patch: { warnings: false } }, g);
    expect(call().body).toEqual({ questReminders: g.settings.questReminders, warnings: false });
  });

  it("uploads a newly cropped photo before saving the profile, with numbers for weight and height", async () => {
    fetchMock.mockImplementation(async () => json(200, { state: next, events: [] }));
    const input = { nickname: "Shadow", realName: "Sung", dateOfBirth: "1995-04-12", gender: "Male", weight: "70.5", height: "178" };
    await api.act({ type: "saveProfile", input, avatar: { avatarId: "up", avatarUrl: "data:image/png;base64,AAA" } }, g);
    expect(fetchMock).toHaveBeenCalledTimes(2);
    expect(call(0)).toMatchObject({ url: "https://api.test/avatar", method: "POST", body: { image: "data:image/png;base64,AAA" } });
    expect(call(1)).toMatchObject({ method: "PATCH", body: { weightKg: 70.5, heightCm: 178, avatarId: "up", nickname: "Shadow" } });
  });

  it("does not upload again when the photo is the one already stored", async () => {
    fetchMock.mockImplementation(async () => json(200, { state: next, events: [] }));
    const input = { nickname: "S", realName: "Sung", dateOfBirth: "1995-04-12", gender: "Male", weight: "70", height: "178" };
    await api.act({ type: "saveProfile", input, avatar: { avatarId: "up", avatarUrl: "https://stored/avatar" } }, g);
    expect(fetchMock).toHaveBeenCalledTimes(1);
  });

  it("onboards with the draft, the photo only when chosen, and the timezone", async () => {
    fetchMock.mockImplementation(async () => json(201, { state: next, events: [] }));
    const draft = {
      realName: " Sung ", dateOfBirth: "1995-04-12", gender: "Male", weight: "70", height: "178",
      domains: [{ id: "pre-career", name: "Career", weight: 5 }], avatarId: "3", uploadUrl: "data:image/png;base64,ZZZ", nickname: " Shadow ",
    };
    await api.onboard(draft, g);
    const body = call().body;
    expect(call().url).toBe("https://api.test/onboarding");
    expect(body).toMatchObject({ nickname: "Shadow", realName: "Sung", weightKg: 70, heightCm: 178, avatarId: "3", domains: [{ name: "Career", weight: 5 }] });
    expect(body).not.toHaveProperty("avatarImage");
    expect(body.timezone).toBe(Intl.DateTimeFormat().resolvedOptions().timeZone);
    await api.onboard({ ...draft, avatarId: "up" }, g);
    expect(call(1).body.avatarImage).toBe("data:image/png;base64,ZZZ");
  });

  it("asks for the state with GET /state", async () => {
    fetchMock.mockImplementation(async () => json(200, { state: next, events: [] }));
    const r = await api.load();
    expect(call()).toMatchObject({ url: "https://api.test/state", method: "GET" });
    expect(r.state.drachmae).toBe(next.drachmae);
  });
});

describe("api repository: when it goes wrong", () => {
  it("a rule error is shown as the server's message and changes nothing", async () => {
    fetchMock.mockImplementation(async () => json(422, { detail: "That rank is locked" }));
    const r = await api.act({ type: "addDaily", input: { name: "Run", domainId: "d1", rank: "C" } }, g);
    expect(r).toMatchObject({ error: "That rank is locked", state: g, events: [] });
    expect(r.stale).toBe(false);
  });

  it.each([404, 409])("a %i means the screen is out of date", async (status) => {
    fetchMock.mockImplementation(async () => json(status, { detail: "Already completed today" }));
    const r = await api.act({ type: "completeDaily", id: "q1" }, g);
    expect(r.error).toBe("Already completed today");
    expect(r.stale).toBe(true);
  });

  it("a server crash gives a plain message, never raw text", async () => {
    fetchMock.mockResolvedValue(new Response("<html>Bad gateway</html>", { status: 502 }));
    const r = await api.act({ type: "buyPotion", id: "p1" }, g);
    expect(r.error).toMatch(/server had a problem/i);
    expect(r.error).not.toMatch(/html/i);
  });

  it("an unreachable server is reported as offline", async () => {
    fetchMock.mockRejectedValue(new TypeError("Failed to fetch"));
    const r = await api.act({ type: "completeDaily", id: "q1" }, g);
    expect(r.offline).toBe(true);
    expect(r.state).toBe(g);
  });

  it("an expired token is renewed once and the request repeated", async () => {
    fetchMock.mockResolvedValueOnce(json(401, { detail: "Session expired" })).mockResolvedValueOnce(json(200, { state: next, events: [] }));
    refreshSession.mockImplementation(async () => {
      session = { access_token: "tok-2" };
      return { data: { session } };
    });
    const r = await api.act({ type: "completeDaily", id: "q1" }, g);
    expect(r.error).toBeUndefined();
    expect(fetchMock).toHaveBeenCalledTimes(2);
    expect(call(1).headers.Authorization).toBe("Bearer tok-2");
  });

  it("a session that can not be renewed means signed out", async () => {
    fetchMock.mockImplementation(async () => json(401, { detail: "Session expired" }));
    refreshSession.mockResolvedValue({ data: { session: null } });
    const r = await api.act({ type: "completeDaily", id: "q1" }, g);
    expect(r.signedOut).toBe(true);
    expect(fetchMock).toHaveBeenCalledTimes(1);
  });

  it("with no session nothing is sent", async () => {
    session = null;
    const r = await api.load();
    expect(r.signedOut).toBe(true);
    expect(fetchMock).not.toHaveBeenCalled();
  });
});

describe("api repository: backup and deletion", () => {
  it("the backup keeps the file name the server chose", async () => {
    fetchMock.mockResolvedValue(new Response(JSON.stringify({ app: "LevelUp" }), { status: 200, headers: { "Content-Disposition": 'attachment; filename="levelup-backup-2026-12-18.json"' } }));
    const b = await api.backup(g);
    expect(b).toMatchObject({ filename: "levelup-backup-2026-12-18.json" });
    expect("json" in b && JSON.parse(b.json)).toEqual({ app: "LevelUp" });
  });

  it("deleting the account sends the confirmation word and reports the server's problem", async () => {
    fetchMock.mockResolvedValueOnce(json(200, { deleted: true })).mockResolvedValueOnce(json(502, { detail: "Your data is deleted, but the sign-in account could not be removed." }));
    expect(await api.deleteAccount()).toBeNull();
    expect(call()).toMatchObject({ url: "https://api.test/account", method: "DELETE", body: { confirm: "DELETE" } });
    expect(await api.deleteAccount()).toMatch(/could not be removed/);
  });
});
