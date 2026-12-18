// Rewrites backend/tests/vectors/parity.json from the TypeScript rules (after an intended rules change).
import { spawnSync } from "node:child_process";

const r = spawnSync("npx", ["vitest", "run", "src/lib/game/parity.test.ts"], {
  stdio: "inherit",
  shell: true,
  env: { ...process.env, WRITE_PARITY_VECTORS: "1" },
});
process.exit(r.status ?? 1);
