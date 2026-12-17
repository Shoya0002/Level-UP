import { expect, test, type Page } from "@playwright/test";

const SHOTS = "test-results/shots";
async function open(page: Page, path: string, scenario = "Default") {
  await page.goto(`${path}${path.includes("?") ? "&" : "?"}noboot=1`);
  await page.getByRole("button", { name: scenario, exact: true }).click();
  await page.waitForTimeout(500);
}
type Lu = { getState: () => { queue: unknown[]; patch: (f: (g: Record<string, unknown>) => Record<string, unknown>) => void } };

test.describe("tablet 768", () => {
  test.use({ viewport: { width: 768, height: 1024 } });
  for (const [name, path] of [["home", "/home"], ["quests", "/quests"], ["special", "/quests?tab=special"], ["market", "/market"], ["inventory", "/market?tab=inventory"], ["stats", "/stats"], ["profile", "/profile"]]) {
    test(`${name}: no sideways scroll`, async ({ page }) => {
      await open(page, path);
      expect(await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 1)).toBe(false);
      await page.screenshot({ path: `${SHOTS}/tablet-${name}.png`, fullPage: true });
    });
  }
});

test.describe("reduced motion", () => {
  test.use({ viewport: { width: 1440, height: 900 }, reducedMotion: "reduce" });

  test("no page transition, overlays show their calm final frame, Continue is focused fast", async ({ page }) => {
    await open(page, "/home");
    await page.getByRole("link", { name: "Quests", exact: true }).click();
    const wrapperStyle = await page.locator("main.page > *").first().getAttribute("style");
    expect(wrapperStyle ?? "").not.toContain("opacity");
    await page.evaluate(() => {
      const lu = (window as unknown as { __lu: Lu }).__lu;
      lu.getState().patch((g) => g);
      (window as unknown as { __lu: { setState: (s: unknown) => void } }).__lu.setState({ queue: [{ type: "levelUp", from: 14, to: 15, nextAt: 525 }] });
    });
    const cont = page.locator("[data-continue]");
    await expect(cont).toBeAttached({ timeout: 4000 });
    await expect(cont).toBeFocused({ timeout: 2000 }); // 250 ms, not the 3.2 s of the animated version
    expect(await page.locator(".rm").count()).toBeGreaterThan(0);
    await page.screenshot({ path: `${SHOTS}/reduced-levelup.png` });
    await cont.click();
    await expect(cont).toHaveCount(0);
  });
});

test.describe("keyboard", () => {
  test.use({ viewport: { width: 1440, height: 900 } });

  test("tab reaches the nav and page controls, with a visible focus ring", async ({ page }) => {
    await open(page, "/home");
    await page.locator(".tb__logo").focus();
    const seen: string[] = [];
    for (let i = 0; i < 14; i++) {
      await page.keyboard.press("Tab");
      const info = await page.evaluate(() => {
        const el = document.activeElement as HTMLElement;
        const cs = getComputedStyle(el);
        return { label: el.getAttribute("aria-label") || el.textContent?.trim().slice(0, 24) || el.tagName, ring: cs.outlineStyle !== "none" && parseFloat(cs.outlineWidth) >= 2 || cs.boxShadow !== "none" };
      });
      seen.push(info.label);
      expect(info.ring, `focus ring on ${info.label}`).toBe(true);
    }
    for (const t of ["Market", "Stats", "Home", "Quests", "Profile"]) expect(seen.join("|")).toContain(t);
  });

  test("a sheet traps focus and gives it back", async ({ page }) => {
    await open(page, "/stats");
    const row = page.getByRole("button", { name: /^Fitness level 15/i });
    await row.focus();
    await page.keyboard.press("Enter");
    const dlg = page.getByRole("dialog");
    await expect(dlg).toBeVisible();
    for (let i = 0; i < 6; i++) {
      await page.keyboard.press("Tab");
      expect(await dlg.evaluate((d) => d.contains(document.activeElement))).toBe(true);
    }
    await page.keyboard.press("Escape");
    await expect(row).toBeFocused();
  });

  test("a daily quest can be completed with the keyboard (hold Space)", async ({ page }) => {
    await open(page, "/home");
    const hold = page.getByRole("button", { name: /hold/i }).first();
    await hold.focus();
    await page.keyboard.down("Space");
    await page.waitForTimeout(1500);
    await page.keyboard.up("Space");
    await expect(page.locator("[data-continue]")).toBeAttached({ timeout: 6000 });
  });
});
