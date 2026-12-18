import { defineConfig } from "@playwright/test";
import { API, DB_URL, FAKE_SUPABASE, JWT_SECRET, WEB } from "./e2e-api/env";

/**
 * Browser tests against the real server: Next.js (API build) -> FastAPI -> Postgres (database levelup_e2e).
 * Only Supabase's sign-in is faked, at the network edge (see e2e-api/auth.ts). Needs Docker (the levelup-db container).
 * Run: npm run e2e:api
 */
export default defineConfig({
  testDir: "e2e-api",
  outputDir: "test-results-api",
  workers: 1,
  timeout: 90000,
  use: { baseURL: WEB, channel: "msedge" },
  webServer: [
    {
      command: "node ../e2e-api/prepare.mjs && uv run uvicorn app.main:app --port 8001",
      cwd: "backend",
      url: `${API}/health`,
      reuseExistingServer: false,
      timeout: 120000,
      env: { DATABASE_URL: DB_URL, SUPABASE_URL: FAKE_SUPABASE, SUPABASE_JWT_SECRET: JWT_SECRET, CORS_ORIGINS: WEB },
    },
    {
      command: "npx next dev -p 3100",
      url: WEB,
      reuseExistingServer: false,
      timeout: 180000,
      env: {
        NEXT_DIST_DIR: ".next-api",
        NEXT_PUBLIC_API_URL: API,
        NEXT_PUBLIC_SUPABASE_URL: FAKE_SUPABASE,
        NEXT_PUBLIC_SUPABASE_ANON_KEY: "e2e-anon-key",
      },
    },
  ],
});
