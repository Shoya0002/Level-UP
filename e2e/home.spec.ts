import { expect, test, type Page } from "@playwright/test";

async function scenario(page: Page, label: string) {
  await page.goto("/home?noboot=1");
  await page.getByRole("button", { name: label, exact: true }).click();
}
async function hold(page: Page, name: string, ms = 1400) {
  const b = page.getByRole("button", { name: `Hold to complete ${name}` });
  const box = (await b.boundingBox())!;
  await page.mouse.move(box.x + box.width / 2, box.y + box.height / 2);
  await page.mouse.down();
  await page.waitForTimeout(ms);
  await page.mouse.up();
}

test.describe("home desktop", () => {
  test.use({ viewport: { width: 1440, height: 900 } });

  test("default state shows player, XP and three pending quests", async ({ page }) => {
    await scenario(page, "Default");
    await expect(page.getByText("DAILY QUESTS HAVE ARRIVED")).toBeVisible();
    await expect(page.getByText("3 REMAINING")).toBeVisible();
    await expect(page.getByText("FAILURE TO COMPLETE WILL APPLY A PENALTY AT DAY END.")).toBeVisible();
    await page.waitForTimeout(900);
    await page.screenshot({ path: "test-results/shots/home-default-1440.png" });
  });

  test("holding completes a quest and plays the overlay", async ({ page }) => {
    await scenario(page, "Default");
    await hold(page, "Budget review");
    await expect(page.locator("[data-continue]")).toBeAttached({ timeout: 4000 });
    await page.waitForTimeout(3600);
    await page.screenshot({ path: "test-results/shots/overlay-quest-1440.png" });
    await page.locator("[data-continue]").click({ force: true, timeout: 8000 });
    await expect(page.getByText("2 REMAINING")).toBeVisible();
    await expect(page.getByText("COMPLETE").first()).toBeVisible();
  });

  test("letting go early does not complete", async ({ page }) => {
    await scenario(page, "Default");
    await hold(page, "Budget review", 300);
    await expect(page.getByText("3 REMAINING")).toBeVisible();
    await expect(page.locator("[data-continue]")).toHaveCount(0);
  });

  test("amber and red banners", async ({ page }) => {
    await scenario(page, "XP at risk (amber)");
    await expect(page.getByText(/XP AT RISK/)).toBeVisible();
    await page.screenshot({ path: "test-results/shots/home-amber-1440.png" });
    await page.getByRole("button", { name: "Level-down risk (red)", exact: true }).click();
    await expect(page.getByText(/LEVEL DOWN RISK/)).toBeVisible();
    await page.screenshot({ path: "test-results/shots/home-red-1440.png" });
  });

  test("cleared, first-time and level 100", async ({ page }) => {
    await scenario(page, "All cleared");
    await expect(page.getByText("DAILY QUESTS CLEARED")).toBeVisible();
    await expect(page.getByText(/RESETS IN/)).toBeVisible();
    await page.getByRole("button", { name: "Level 100", exact: true }).click();
    await expect(page.getByText("MAX LEVEL")).toBeVisible();
    await page.getByRole("button", { name: "New player", exact: true }).click();
  });

  test("daily report shows first and is acknowledged", async ({ page }) => {
    await scenario(page, "Day ended (report)");
    await expect(page.getByRole("dialog", { name: "Daily report" })).toBeVisible();
    await page.waitForTimeout(1200);
    await page.screenshot({ path: "test-results/shots/report-1440.png" });
    await page.getByRole("button", { name: "Acknowledge" }).click();
    await expect(page.getByRole("dialog", { name: "Daily report" })).toHaveCount(0);
    await expect(page.getByText("DAILY QUESTS HAVE ARRIVED")).toBeVisible();
  });
});

test.describe("home phone", () => {
  test.use({ viewport: { width: 390, height: 844 } });
  test("stacked layout", async ({ page }) => {
    await scenario(page, "Default");
    await expect(page.getByText("DAILY QUESTS HAVE ARRIVED")).toBeVisible();
    await page.waitForTimeout(900);
    await page.screenshot({ path: "test-results/shots/home-default-390.png" });
    await page.getByRole("button", { name: "Day ended (report)", exact: true }).click();
    await expect(page.getByRole("dialog", { name: "Daily report" })).toBeVisible();
    await page.waitForTimeout(1200);
    await page.screenshot({ path: "test-results/shots/report-390.png" });
  });
});
