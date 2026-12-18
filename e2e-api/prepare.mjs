// Creates the levelup_e2e database (if needed) and brings it up to date. Run from backend/ (see playwright.api.config.ts).
import { execSync } from "node:child_process";

try {
  execSync('docker exec levelup-db psql -U levelup -d postgres -c "CREATE DATABASE levelup_e2e"', { stdio: "ignore" });
} catch {
  // already there
}
execSync("uv run alembic upgrade head", {
  stdio: "inherit",
  env: { ...process.env, DATABASE_URL: "postgresql+psycopg://levelup:levelup@localhost:54329/levelup_e2e" },
});
