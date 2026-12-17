import { expect, test, type Page } from "@playwright/test";

const SHOTS = "test-results/shots";
async function open(page: Page, path: string, scenario?: string) {
  await page.goto(`${path}${path.includes("?") ? "&" : "?"}noboot=1`);
  if (scenario) await page.getByRole("button", { name: scenario, exact: true }).click();
}

test.describe("stats desktop", () => {
  test.use({ viewport: { width: 1440, height: 900 } });

  test("renders every block with history, and the radar lazy-loads", async ({ page }) => {
    await open(page, "/stats", "Default");
    await expect(page.getByText("[ MASTER XP ]")).toBeVisible();
    await expect(page.getByText("[ DOMAIN RADAR ]")).toBeVisible();
    await expect(page.locator(".recharts-radar-polygon")).toBeVisible({ timeout: 8000 });
    await expect(page.getByRole("button", { name: /^Fitness level 15/i })).toBeVisible();
    await expect(page.getByText("[ CONSISTENCY · LAST 90 DAYS ]")).toBeVisible();
    await expect(page.locator(".st-gc.ok").first()).toBeVisible();
    await expect(page.locator(".st-gc.part").first()).toBeVisible();
    await expect(page.locator(".st-gc.fail").first()).toBeVisible();
    await expect(page.getByRole("list", { name: "Special quest log" }).getByRole("listitem")).toHaveCount(5);
    await expect(page.getByRole("list", { name: "Rank history" }).getByRole("listitem")).toHaveCount(3);
    await page.waitForTimeout(1200);
    await page.screenshot({ path: `${SHOTS}/stats-1440.png`, fullPage: false });
    await page.locator(".page").evaluate((el) => el.scrollTo(0, 99999));
    await page.mouse.wheel(0, 4000);
    await page.waitForTimeout(300);
    await page.screenshot({ path: `${SHOTS}/stats-1440-bottom.png` });
  });

  test("radar tooltip shows the level out of 100", async ({ page }) => {
    await open(page, "/stats", "Default");
    const dot = page.locator(".recharts-radar-dot").first();
    await expect(dot).toBeVisible({ timeout: 8000 });
    await page.waitForTimeout(1000);
    await dot.hover({ force: true });
    await expect(page.locator(".st-tip")).toContainText("/ 100");
  });

  test("domain sheet: level, gained vs lost, quests, suggestions; Esc closes", async ({ page }) => {
    await open(page, "/stats", "Default");
    await page.getByRole("button", { name: /^Studies level 17/i }).click();
    const dlg = page.getByRole("dialog", { name: "STUDIES" });
    await expect(dlg.getByText("XP GAINED · 30 DAYS")).toBeVisible();
    await expect(dlg.getByText("XP LOST · 30 DAYS")).toBeVisible();
    await expect(dlg.getByText("QUESTS COMPLETED")).toBeVisible();
    await expect(dlg.getByText("SYSTEM SUGGESTS")).toBeVisible();
    await expect(dlg.getByText("Read 20 pages").first()).toBeVisible();
    await page.screenshot({ path: `${SHOTS}/stats-domain-1440.png` });
    await page.keyboard.press("Escape");
    await expect(dlg).toHaveCount(0);
  });

  test("day sheet is read only and shows the quests of that day", async ({ page }) => {
    await open(page, "/stats", "Default");
    await page.locator(".st-gc.part").first().click();
    const dlg = page.getByRole("dialog");
    await expect(dlg.getByText("PARTIAL DAY")).toBeVisible();
    await expect(dlg.getByText("READ ONLY. THIS DAY CAN NOT BE CHANGED.")).toBeVisible();
    await expect(dlg.getByText("Morning workout")).toBeVisible();
    await expect(dlg.getByRole("button")).toHaveCount(1); // only Close
    await page.screenshot({ path: `${SHOTS}/stats-day-1440.png` });
    await page.keyboard.press("Escape");
    await page.locator(".st-gc.today").click();
    await expect(page.getByRole("dialog").getByText("Today is still in progress")).toBeVisible();
  });

  test("special quest log filters by outcome and rank", async ({ page }) => {
    await open(page, "/stats", "Default");
    const rows = page.getByRole("list", { name: "Special quest log" }).getByRole("listitem");
    await page.getByRole("group", { name: "Filter by outcome" }).getByRole("button", { name: "Failed" }).click();
    await expect(rows).toHaveCount(2);
    await page.getByRole("group", { name: "Filter by outcome" }).getByRole("button", { name: "Completed" }).click();
    await expect(rows).toHaveCount(3);
    await page.getByRole("group", { name: "Filter by rank" }).getByRole("button", { name: "S", exact: true }).click();
    await expect(page.getByText("No quests match these filters.")).toBeVisible();
    await page.getByRole("group", { name: "Filter by rank" }).getByRole("button", { name: "B", exact: true }).click();
    await expect(rows).toHaveCount(1);
    await expect(rows.first()).toContainText("Ship the portfolio site");
    await expect(page.getByRole("button", { name: /delete/i })).toHaveCount(0);
  });

  test("new player: every block shows its empty state", async ({ page }) => {
    await open(page, "/stats", "No history");
    await expect(page.getByText("NO DATA YET. EACH DAY YOU COMPLETE QUESTS FILLS A SQUARE.")).toBeVisible();
    await expect(page.getByText("No special quests yet.")).toBeVisible();
    await expect(page.getByText("No rank changes yet. You start as a Peasant (E).")).toBeVisible();
    await page.getByRole("button", { name: /^Fitness level 1 /i }).click();
    await expect(page.getByText("No quests completed in this domain yet.")).toBeVisible();
    await page.screenshot({ path: `${SHOTS}/stats-new-1440.png` });
  });
});

test.describe("stats phone", () => {
  test.use({ viewport: { width: 390, height: 844 } });

  test("stacks in one column, sheets come from the bottom", async ({ page }) => {
    await open(page, "/stats", "Default");
    await expect(page.locator(".recharts-radar-polygon")).toBeVisible({ timeout: 8000 });
    await page.waitForTimeout(1200);
    const over = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 1);
    expect(over).toBe(false);
    await page.screenshot({ path: `${SHOTS}/stats-390.png` });
    await page.getByRole("button", { name: /^Fitness level 15/i }).click();
    const dlg = page.getByRole("dialog", { name: "FITNESS" });
    await expect(dlg).toBeVisible();
    const box = await dlg.boundingBox();
    expect(box!.y + box!.height).toBeGreaterThan(830);
    expect(box!.width).toBeGreaterThan(380);
    await page.screenshot({ path: `${SHOTS}/stats-domain-390.png` });
    await page.keyboard.press("Escape");
    await page.locator(".st-gc.fail").first().click();
    await page.screenshot({ path: `${SHOTS}/stats-day-390.png` });
  });
});
