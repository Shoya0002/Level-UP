import { expect, test, type Page } from "@playwright/test";

const SHOTS = "test-results/shots";
async function open(page: Page, path: string, scenario?: string) {
  await page.goto(`${path}${path.includes("?") ? "&" : "?"}noboot=1`);
  if (scenario) await page.getByRole("button", { name: scenario, exact: true }).click();
}
const cont = (page: Page) => page.locator("[data-continue]");
async function dismiss(page: Page, shot?: string) {
  await expect(cont(page)).toBeAttached({ timeout: 6000 });
  await page.waitForTimeout(4600);
  if (shot) await page.screenshot({ path: `${SHOTS}/${shot}.png` });
  await cont(page).click({ force: true });
  await expect(cont(page)).toHaveCount(0);
}
const balance = (page: Page) => page.locator(".tb").getByText(/^[\d,]+$/).first();

test.describe("market desktop", () => {
  test.use({ viewport: { width: 1440, height: 900 } });

  test("marketplace shows cards, filters by rank", async ({ page }) => {
    await open(page, "/market", "Default");
    await expect(page.getByRole("button", { name: /^Rank [A-S] .*Gaming night/ })).toBeVisible();
    await page.waitForTimeout(900);
    await page.screenshot({ path: `${SHOTS}/market-1440.png` });
    await page.getByRole("button", { name: "B", exact: true }).click();
    await expect(page.getByRole("button", { name: /^Rank [A-S] .*Gaming night/ })).toBeVisible();
    await expect(page.getByRole("button", { name: /^Rank [A-S] .*Nap/ })).toHaveCount(0);
    await page.getByRole("button", { name: "S", exact: true }).click();
    await expect(page.getByRole("button", { name: /^Rank [A-S] .*Day of nothing/ })).toBeVisible();
  });

  test("buy: contract, overlay, balance drops, potion lands in the inventory", async ({ page }) => {
    await open(page, "/market", "Default");
    await page.getByRole("button", { name: /^Rank [A-S] .*Cheat meal/ }).click();
    const dlg = page.getByRole("dialog", { name: "Buy potion" });
    await expect(dlg.getByText("This potion grants temporary permission.")).toBeVisible();
    await page.screenshot({ path: `${SHOTS}/market-contract-1440.png` });
    await dlg.getByRole("button", { name: "Buy potion" }).click();
    await dismiss(page, "overlay-buy-1440");
    await expect(page.locator(".tb")).toContainText("940");
    await page.getByRole("tab", { name: "Inventory" }).click();
    await expect(page).toHaveURL(/tab=inventory/);
    await expect(page.getByRole("button", { name: /^Rank [A-S] .*Cheat meal.*×2/ })).toBeVisible();
  });

  test("can't afford: contract has Buy disabled", async ({ page }) => {
    await open(page, "/market", "Low balance");
    await expect(page.getByText("Need 1,410 more")).toBeVisible();
    await page.getByRole("button", { name: /^Rank [A-S] .*Weekend away/ }).click();
    const dlg = page.getByRole("dialog", { name: "Buy potion" });
    await expect(dlg.getByText("Need 1,410 more Drachmae")).toBeVisible();
    await expect(dlg.getByRole("button", { name: "Buy potion" })).toBeDisabled();
    await page.screenshot({ path: `${SHOTS}/market-poor-1440.png` });
    await page.keyboard.press("Escape");
    await expect(dlg).toHaveCount(0);
  });

  test("create a potion: validation, then it is listed and costs nothing", async ({ page }) => {
    await open(page, "/market", "Default");
    await page.getByRole("button", { name: "+ Create potion" }).click();
    const save = page.getByRole("button", { name: "Create potion" }).last();
    await expect(save).toBeDisabled();
    await page.getByLabel("Potion name").fill("L");
    await expect(page.getByText("NAME IS TOO SHORT")).toBeVisible();
    await page.getByLabel("Potion name").fill("Long bath");
    await page.getByRole("button", { name: "Rank D", exact: true }).click();
    await page.getByLabel("Cost").fill("0");
    await expect(page.getByText("INVALID COST")).toBeVisible();
    await page.getByLabel("Cost").fill("150");
    await page.getByLabel("Category").selectOption("Rest");
    await page.getByLabel("Usage rule").fill("Use anytime.");
    await page.waitForTimeout(400);
    await page.screenshot({ path: `${SHOTS}/market-form-1440.png` });
    await save.click();
    await expect(page.getByRole("button", { name: /^Rank [A-S] .*Long bath/ })).toBeVisible();
    await expect(page.locator(".tb")).toContainText("1,240");
  });

  test("edit and remove a listing; owned copies stay in the inventory", async ({ page }) => {
    await open(page, "/market", "Default");
    await page.getByRole("button", { name: "Edit Nap" }).click({ force: true });
    await page.getByLabel("Potion name").fill("Power nap");
    await page.getByRole("button", { name: "Save potion" }).click();
    await expect(page.getByRole("button", { name: /^Rank [A-S] .*Power nap/ })).toBeVisible();
    await page.getByRole("button", { name: "Remove Power nap" }).click({ force: true });
    await expect(page.getByRole("button", { name: "Keep potion" })).toBeFocused();
    await page.getByRole("button", { name: "Remove potion" }).click();
    await expect(page.getByRole("button", { name: /^Rank [A-S] .*Power nap/ })).toHaveCount(0);
    await page.getByRole("tab", { name: "Inventory" }).click();
    await expect(page.getByRole("button", { name: /^Rank [A-S] .*Power nap.*×3/ })).toBeVisible();
  });

  test("empty marketplace", async ({ page }) => {
    await open(page, "/market", "No potions");
    await expect(page.getByText("No potions in the market")).toBeVisible();
    await page.getByRole("tab", { name: "Inventory" }).click();
    await expect(page.getByText("No potions owned")).toBeVisible();
  });

  test("inventory: groups by rank, empty ranks, filter, use a potion", async ({ page }) => {
    await open(page, "/market?tab=inventory", "Default");
    await expect(page.getByText("7 POTIONS OWNED")).toBeVisible();
    await expect(page.getByText("No S-Rank potions owned")).toBeVisible();
    await expect(page.getByText("No A-Rank potions owned")).toBeVisible();
    await page.waitForTimeout(900);
    await page.screenshot({ path: `${SHOTS}/inventory-1440.png` });
    await page.getByRole("button", { name: "C", exact: true }).click();
    await expect(page.getByRole("button", { name: /^Rank [A-S] .*Gaming night/ })).toHaveCount(0);
    await page.getByRole("button", { name: "All", exact: true }).click();
    await page.getByRole("button", { name: /^Rank [A-S] .*Gaming night.*×1/ }).click();
    const sheet = page.getByRole("dialog", { name: "Potion detail" });
    await expect(sheet.getByText("×1")).toBeVisible();
    await page.screenshot({ path: `${SHOTS}/inventory-sheet-1440.png` });
    await sheet.getByRole("button", { name: "Use potion" }).click();
    await dismiss(page, "overlay-use-1440");
    await expect(sheet.getByText("PERMISSION GRANTED")).toBeVisible();
    await expect(sheet.getByText("None left. Buy it again in the Marketplace.")).toBeVisible();
    await expect(sheet.getByRole("button", { name: "Use potion" })).toBeDisabled();
    await page.screenshot({ path: `${SHOTS}/inventory-zero-1440.png` });
    await page.keyboard.press("Escape");
    await expect(page.getByRole("button", { name: /^Rank [A-S] .*Gaming night/ })).toHaveCount(0);
    await expect(page.getByText("6 POTIONS OWNED")).toBeVisible();
  });
});

test.describe("market phone", () => {
  test.use({ viewport: { width: 390, height: 844 } });
  test("cards stack; contract and sheets fit", async ({ page }) => {
    await open(page, "/market", "Default");
    await page.waitForTimeout(900);
    await page.screenshot({ path: `${SHOTS}/market-390.png` });
    await page.getByRole("button", { name: /^Rank [A-S] .*Cheat meal/ }).click();
    await page.waitForTimeout(300);
    await page.screenshot({ path: `${SHOTS}/market-contract-390.png` });
    await page.keyboard.press("Escape");
    await page.getByRole("button", { name: "+ Create potion" }).click();
    await page.waitForTimeout(300);
    await page.screenshot({ path: `${SHOTS}/market-form-390.png` });
    await page.keyboard.press("Escape");
    await page.getByRole("tab", { name: "Inventory" }).click();
    await page.waitForTimeout(900);
    await page.screenshot({ path: `${SHOTS}/inventory-390.png` });
  });
});
