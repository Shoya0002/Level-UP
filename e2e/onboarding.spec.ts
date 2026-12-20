import { expect, test, type Page } from "@playwright/test";

// 1x1 transparent-ish PNG scaled up by the browser is enough to exercise the crop step.
const PNG = Buffer.from(
  "iVBORw0KGgoAAAANSUhEUgAAAGQAAABkCAIAAAD/gAIDAAAAWElEQVR42u3QQQEAAAQAMNK/9AqQY1uCs2oyJVKlSpUqVapUqVKlSpUqVapUqVKlSpUqVapUqVKlSpUqVapUqVKlSpUqVapUqVKlSpUqVapUqVKlSpUqVapUqVKlzwNJ4wGBk2eP7wAAAABJRU5ErkJggg==",
  "base64",
);

async function fillDetails(page: Page) {
  await page.getByLabel("Real name").fill("Sung Jin");
  await page.getByLabel("Date of birth").fill("1998-04-12");
  await page.getByRole("radio", { name: "Male", exact: true }).click();
  await page.getByLabel("Weight in kilograms").fill("72");
  await page.getByLabel("Height in centimetres").fill("178");
}

test.describe("boot", () => {
  test.use({ viewport: { width: 1440, height: 900 } });

  test("plays 5 seconds, then Welcome for a new player", async ({ page }) => {
    await page.goto("/?scenario=newPlayer");
    const t0 = Date.now();
    await expect(page.getByText("SYSTEM ONLINE")).toBeAttached();
    await expect(page).toHaveURL(/\/welcome$/, { timeout: 9000 });
    const took = Date.now() - t0;
    expect(took).toBeGreaterThan(4200); // cannot be skipped early
    expect(took).toBeLessThan(8000);
  });

  test("a deep link plays boot first and then returns to the page", async ({ page }) => {
    await page.goto("/home");
    // boot gate shows (not the Home screen) ...
    await expect(page).toHaveURL(/\/\?next=%2Fhome|\/$/);
    await expect(page.getByText("SYSTEM ONLINE")).toBeAttached();
    // ... then back to /home (the default mock player is already onboarded)
    await expect(page).toHaveURL(/\/home$/, { timeout: 9000 });
  });

  test("reduced motion shows one calm frame and continues sooner", async ({ browser }) => {
    const ctx = await browser.newContext({ reducedMotion: "reduce", viewport: { width: 1440, height: 900 } });
    const page = await ctx.newPage();
    await page.goto("/home");
    await expect(page.getByRole("status", { name: "System online" })).toBeAttached();
    await expect(page).toHaveURL(/\/home$/, { timeout: 5000 });
    await ctx.close();
  });
});

for (const s of [{ name: "desktop", width: 1440, height: 900 }, { name: "phone", width: 390, height: 844 }]) {
  test.describe(`onboarding ${s.name}`, () => {
    test.use({ viewport: { width: s.width, height: s.height } });

    test("welcome to home, full flow", async ({ page }) => {
      await page.goto("/home?noboot=1");
      await page.getByRole("button", { name: "New player" }).click();
      await expect(page).toHaveURL(/\/welcome$/);

      await expect(page.getByRole("heading", { name: "LEVEL UP" })).toBeVisible();
      const cta = page.getByRole("link", { name: /INITIALIZE PROFILE/ });
      await expect(cta).toBeVisible({ timeout: 6000 });
      await page.waitForTimeout(500);
      await page.screenshot({ path: `test-results/ob-welcome-${s.name}.png` });
      await cta.click();

      // step 1: Register stays disabled until every field is valid
      await expect(page.getByRole("heading", { name: "PLAYER REGISTRATION" })).toBeVisible();
      const reg = page.getByRole("button", { name: "Register" });
      await expect(reg).toBeDisabled();
      await page.getByLabel("Weight in kilograms").fill("5");
      await expect(page.getByText("INVALID WEIGHT")).toBeVisible();
      await page.screenshot({ path: `test-results/ob-details-error-${s.name}.png` });
      await fillDetails(page);
      await expect(page.getByText("INVALID WEIGHT")).toHaveCount(0);
      await expect(reg).toBeEnabled();
      await page.screenshot({ path: `test-results/ob-details-${s.name}.png` });
      await reg.click();

      // step 2: presets, weights, add, remove, last domain
      await expect(page.getByRole("heading", { name: "DOMAIN CONFIGURATION" })).toBeVisible();
      for (const n of ["Career", "Health", "Studies"]) await expect(page.getByText(n, { exact: true })).toBeVisible();
      await page.getByRole("radiogroup", { name: "Weight of Career" }).getByRole("radio", { name: "Weight 9" }).click();
      await expect(page.getByLabel("Weight 9", { exact: true }).first()).toBeVisible();
      await page.getByRole("button", { name: "Add domain" }).click();
      await page.getByLabel("Domain name").fill("Finance");
      await page.getByRole("button", { name: "Add domain" }).last().click();
      await expect(page.getByText("Finance", { exact: true })).toBeVisible();
      await page.screenshot({ path: `test-results/ob-domains-${s.name}.png` });
      for (const n of ["Career", "Health", "Studies", "Finance"]) await page.getByRole("button", { name: `Remove ${n}` }).click();
      await expect(page.getByText("At least one domain required")).toBeVisible();
      await expect(page.getByRole("button", { name: "Continue" })).toBeDisabled();
      await page.getByRole("button", { name: "Add domain" }).click();
      await page.getByLabel("Domain name").fill("Career");
      await page.getByRole("button", { name: "Add domain" }).last().click();
      await page.getByRole("button", { name: "Continue" }).click();

      // step 3: avatar, upload + crop, nickname, enter
      await expect(page.getByRole("heading", { name: "PLAYER CREATION" })).toBeVisible();
      const enter = page.getByRole("button", { name: "Enter the system" });
      await expect(enter).toBeDisabled();
      await page.getByRole("button", { name: "Avatar 03" }).click();
      await page.locator('input[type="file"]').setInputFiles({ name: "me.png", mimeType: "image/png", buffer: PNG });
      await expect(page.getByRole("dialog", { name: "Crop your photo" })).toBeVisible();
      await page.screenshot({ path: `test-results/ob-crop-${s.name}.png` });
      await page.getByRole("button", { name: "Use photo" }).click();
      await expect(page.getByRole("button", { name: "Your photo" })).toHaveAttribute("aria-pressed", "true");
      await page.getByLabel("Nickname").fill("SungJinWooABCDEFGHIJ");
      await expect(page.getByLabel("Nickname")).toHaveValue("SungJinWooABCDE"); // 15 max
      await expect(page.getByText("15/15")).toBeVisible();
      await page.screenshot({ path: `test-results/ob-player-${s.name}.png` });
      await enter.click();
      await expect(page.getByText("WELCOME,")).toBeVisible();
      await page.waitForTimeout(1800);
      await page.screenshot({ path: `test-results/ob-moment-${s.name}.png` });
      await expect(page).toHaveURL(/\/home$/, { timeout: 6000 });
      await expect(page.getByRole("status", { name: /Drachmae balance 0/ })).toBeVisible();

      // the first visit to Home opens the System guide: pages, Skip is gone on the last page, then it stays closed
      const guide = page.getByRole("dialog", { name: "System guide" });
      await expect(guide).toBeVisible();
      await expect(guide.getByText("01 / 06")).toBeVisible();
      await page.screenshot({ path: `test-results/ob-guide-${s.name}.png` });
      await guide.getByRole("button", { name: "Next" }).click();
      await expect(guide.getByRole("heading", { name: "Daily quests" })).toBeVisible();
      await guide.getByRole("button", { name: "Page 6: Track your progress" }).click();
      await expect(guide.getByRole("button", { name: "Skip" })).toHaveCount(0);
      await guide.getByRole("button", { name: "Enter the system" }).click();
      await expect(guide).toHaveCount(0);
    });
  });
}

// Screenshots of the boot sequence at three moments (looked at by a person; no assertions on pixels).
for (const s of [{ name: "desktop", width: 1440, height: 900 }, { name: "phone", width: 390, height: 844 }]) {
  test(`boot frames ${s.name}`, async ({ page }) => {
    await page.setViewportSize({ width: s.width, height: s.height });
    await page.goto("/?scenario=newPlayer");
    const start = Date.now();
    for (const t of [1.4, 2.6, 4.3]) {
      await page.waitForTimeout(Math.max(0, t * 1000 - (Date.now() - start)));
      await page.screenshot({ path: `test-results/boot-${s.name}-${t}.png` });
    }
  });
}
