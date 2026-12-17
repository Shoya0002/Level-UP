import { expect, test } from "@playwright/test";

// Runs only against a production build: PROD_URL=http://localhost:3100 npx playwright test e2e/prod.spec.ts
const PROD = process.env.PROD_URL;
test.skip(!PROD, "set PROD_URL to a running `next start`");

test("production build has none of the dev helpers", async ({ page }) => {
  await page.goto(`${PROD}/home?noboot=1&scenario=newPlayer`);
  // ?noboot is ignored: the boot screen plays and the app waits behind it
  await expect(page).toHaveURL(/\/\?next=%2Fhome/);
  await expect(page.getByText(/SYSTEM/i).first()).toBeVisible();
  expect(await page.evaluate(() => typeof (window as unknown as { __lu?: unknown }).__lu)).toBe("undefined");
  await page.waitForTimeout(6500); // the 5 s boot
  await expect(page).toHaveURL(/\/home/);
  await expect(page.locator(".dev-strip")).toHaveCount(0);
  await expect(page.getByText("PREVIEW STATE")).toHaveCount(0);
  await expect(page.getByRole("button", { name: "New player", exact: true })).toHaveCount(0);
  expect(await page.evaluate(() => typeof (window as unknown as { __lu?: unknown }).__lu)).toBe("undefined");
  // ?scenario is ignored too: still the default player on Home
  await expect(page.getByRole("heading", { name: "Shoya" })).toBeVisible();
});

test("Recharts and the overlay engine are loaded only when needed", async ({ page }) => {
  const js: { url: string; kb: number }[] = [];
  page.on("response", async (r) => {
    if (r.url().includes("/_next/static/") && r.url().endsWith(".js")) js.push({ url: r.url(), kb: Math.round((await r.body()).length / 1024) });
  });
  await page.goto(`${PROD}/home`);
  await page.waitForURL(/\/home/, { timeout: 12000 });
  await page.waitForTimeout(800);
  const home = js.reduce((a, x) => a + x.kb, 0);
  const homeUrls = js.length;
  // CLS on Stats
  await page.evaluate(() => { (window as unknown as { cls: number }).cls = 0; new PerformanceObserver((l) => { for (const e of l.getEntries() as unknown as { value: number; hadRecentInput: boolean }[]) if (!e.hadRecentInput) (window as unknown as { cls: number }).cls += e.value; }).observe({ type: "layout-shift", buffered: true }); });
  await page.getByRole("link", { name: "Stats", exact: true }).click();
  await expect(page.locator(".recharts-radar-polygon")).toBeVisible({ timeout: 8000 });
  await page.waitForTimeout(1500);
  const stats = js.reduce((a, x) => a + x.kb, 0);
  const cls = await page.evaluate(() => (window as unknown as { cls: number }).cls);
  console.log(`JS on Home: ${home} KB in ${homeUrls} files. After opening Stats: ${stats} KB (Recharts +${stats - home} KB). CLS on Stats: ${cls.toFixed(3)}`);
  expect(stats - home).toBeGreaterThan(50); // Recharts really arrived with Stats, not before
  expect(cls).toBeLessThan(0.1);
});
