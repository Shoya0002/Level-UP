import { createHmac, randomUUID } from "node:crypto";
import { execFileSync } from "node:child_process";
import type { Page } from "@playwright/test";
import { FAKE_SUPABASE, JWT_SECRET, WEB } from "./env";

const b64 = (o: unknown) => Buffer.from(JSON.stringify(o)).toString("base64url");

/** An access token the server accepts (it is configured with the same secret, as an old Supabase project would be). */
export function token(sub: string, secondsValid = 3600): string {
  const h = b64({ alg: "HS256", typ: "JWT" });
  const now = Math.floor(Date.now() / 1000);
  const p = b64({ sub, aud: "authenticated", iss: `${FAKE_SUPABASE}/auth/v1`, iat: now, exp: now + secondsValid, role: "authenticated" });
  return `${h}.${p}.${createHmac("sha256", JWT_SECRET).update(`${h}.${p}`).digest("base64url")}`;
}

export const PASSWORD = "correct-horse-battery";

/** Runs SQL against the test database. */
export function sql(q: string): string {
  return execFileSync("docker", ["exec", "levelup-db", "psql", "-U", "levelup", "-d", "levelup_e2e", "-tA", "-c", q], { encoding: "utf8" }).trim();
}

export interface FakeUser { id: string; email: string }
export const newUser = (): FakeUser => ({ id: randomUUID(), email: `player-${randomUUID().slice(0, 8)}@example.com` });

/** Answers the browser's calls to Supabase Auth: sign-in works for PASSWORD, sign-up asks for email confirmation. */
export async function fakeSupabase(page: Page, user: FakeUser, calls: string[] = []) {
  const cors = { "Access-Control-Allow-Origin": WEB, "Access-Control-Allow-Headers": "*", "Access-Control-Allow-Methods": "*" };
  await page.route(`${FAKE_SUPABASE}/**`, async (route) => {
    const req = route.request();
    const path = new URL(req.url()).pathname;
    if (req.method() === "OPTIONS") return route.fulfill({ status: 204, headers: cors });
    calls.push(`${req.method()} ${path}`);
    const json = (status: number, body: unknown) => route.fulfill({ status, headers: { ...cors, "Content-Type": "application/json" }, body: JSON.stringify(body) });
    const account = { id: user.id, aud: "authenticated", role: "authenticated", email: user.email, app_metadata: {}, user_metadata: {}, created_at: new Date().toISOString() };
    if (path.endsWith("/token")) {
      const body = JSON.parse(req.postData() ?? "{}");
      if (body.password !== PASSWORD) return json(400, { code: "invalid_credentials", error_code: "invalid_credentials", msg: "Invalid login credentials", message: "Invalid login credentials" });
      const now = Math.floor(Date.now() / 1000);
      return json(200, { access_token: token(user.id), token_type: "bearer", expires_in: 3600, expires_at: now + 3600, refresh_token: "refresh-token", user: account });
    }
    if (path.endsWith("/signup")) return json(200, { ...account, identities: [], confirmation_sent_at: new Date().toISOString() });
    if (path.endsWith("/recover")) return json(200, {});
    if (path.endsWith("/logout")) return route.fulfill({ status: 204, headers: cors });
    return json(404, { msg: "not found" });
  });
}
