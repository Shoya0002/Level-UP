import AxeBuilder from "@axe-core/playwright";
import { expect, test, type Page } from "@playwright/test";

async function open(page: Page, path: string, scenario = "Default") {
  await page.goto(`${path}${path.includes("?") ? "&" : "?"}noboot=1`);
  await page.getByRole("button", { name: scenario, exact: true }).click();
  await page.waitForTimeout(700); // page transition and entrance animations
}
async function scan(page: Page, what: string) {
  const r = await new AxeBuilder({ page }).withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"]).exclude(".dev-strip, [data-dev]").analyze();
  const msg = r.violations.map((v) => `${v.id} (${v.impact}): ${v.help}\n   ${v.nodes.slice(0, 3).map((n) => n.target.join(" ")).join("\n   ")}`).join("\n");
  expect(msg, what).toBe("");
}

const SCREENS: [string, string, string][] = [
  ["Home", "/home", "Default"],
  ["Home amber", "/home", "XP at risk (amber)"],
  ["Home red", "/home", "Level-down risk (red)"],
  ["Home cleared", "/home", "All cleared"],
  ["Quests daily", "/quests", "Default"],
  ["Quests special", "/quests?tab=special", "Default"],
  ["Quests empty", "/quests", "No quests"],
  ["Market", "/market", "Default"],
  ["Market poor", "/market", "Low balance"],
  ["Market empty", "/market", "No potions"],
  ["Inventory", "/market?tab=inventory", "Default"],
  ["Stats", "/stats", "Default"],
  ["Stats new", "/stats", "No history"],
  ["Profile", "/profile", "Default"],
];

for (const vp of [{ w: 1440, h: 900 }, { w: 390, h: 844 }]) {
  test.describe(`axe ${vp.w}`, () => {
    test.use({ viewport: { width: vp.w, height: vp.h } });
    for (const [name, path, sc] of SCREENS) {
      test(name, async ({ page }) => {
        await open(page, path, sc);
        await scan(page, name);
      });
    }
    test("sheets and dialogs", async ({ page }) => {
      await open(page, "/stats");
      await page.getByRole("button", { name: /^Fitness level/i }).click();
      await scan(page, "domain sheet");
      await page.keyboard.press("Escape");
      await page.locator(".st-gc.part").first().click();
      await scan(page, "day sheet");
      await page.keyboard.press("Escape");
      await page.goto("/profile?noboot=1");
      await page.getByRole("button", { name: "Default", exact: true }).click();
      await page.getByRole("button", { name: "Delete Finance" }).click();
      await scan(page, "delete domain dialog");
      await page.keyboard.press("Escape");
      await page.getByRole("button", { name: "Delete account" }).click();
      await scan(page, "delete account dialog");
      await page.keyboard.press("Escape");
      await page.getByRole("button", { name: "Change avatar" }).click();
      await scan(page, "avatar sheet");
    });
    test("market sheets", async ({ page }) => {
      await open(page, "/market");
      await page.getByRole("button", { name: /^Rank [A-S] .*Cheat meal/ }).click();
      await scan(page, "contract");
      await page.keyboard.press("Escape");
      await page.getByRole("button", { name: /Create potion/ }).first().click();
      await scan(page, "create potion");
    });
    test("quests sheets", async ({ page }) => {
      await open(page, "/quests?tab=special");
      await page.getByRole("button", { name: /new/i }).first().click();
      await scan(page, "special form");
    });
  });
}
