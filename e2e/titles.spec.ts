import { expect, test, type Page } from "@playwright/test";

const SHOTS = "test-results/shots";
async function open(page: Page, path: string) {
  await page.goto(`${path}${path.includes("?") ? "&" : "?"}noboot=1`);
  await page.getByRole("button", { name: "Default", exact: true }).click();
  await page.waitForTimeout(400);
}
const play = (page: Page, name: string, line: string) =>
  page.evaluate(([n, l]) => (window as unknown as { __lu: { setState: (s: unknown) => void } }).__lu.setState({ queue: [{ type: "titleAcquired", key: "unbroken", name: n, line: l }] }), [name, line]);

test.describe("titles desktop", () => {
  test.use({ viewport: { width: 1440, height: 1400 } });

  test("the Titles window lists earned titles; one can be shown under the nickname and removed again", async ({ page }) => {
    await open(page, "/profile");
    await expect(page.getByText("[ TITLES ]")).toBeVisible();
    await expect(page.getByTestId("equipped-title")).toHaveCount(0);
    const unbroken = page.getByRole("button", { name: /Unbroken/ });
    await expect(unbroken).toHaveAttribute("aria-pressed", "false");
    await unbroken.click();
    await expect(unbroken).toHaveAttribute("aria-pressed", "true");
    await expect(page.getByTestId("equipped-title")).toHaveText("Unbroken");
    await page.screenshot({ path: `${SHOTS}/titles-profile-1440.png` });
    await page.getByRole("link", { name: "Home", exact: true }).click();
    await expect(page.getByTestId("equipped-title")).toHaveText("Unbroken");
    await page.getByRole("link", { name: "Profile", exact: true }).click();
    await page.getByRole("button", { name: /Unbroken/ }).click();
    await expect(page.getByTestId("equipped-title")).toHaveCount(0);
  });

  test("TITLE ACQUIRED plays as an event overlay and Continue closes it", async ({ page }) => {
    await open(page, "/home");
    await play(page, "Knight of Discipline", "Reach C-rank overall.");
    const cont = page.locator("[data-continue]");
    await expect(cont).toBeVisible({ timeout: 6000 });
    await expect(page.getByText("TITLE ACQUIRED")).toBeVisible();
    await expect(page.getByText("KNIGHT OF DISCIPLINE")).toBeVisible();
    await expect(page.getByText("REACH C-RANK OVERALL")).toBeVisible();
    await page.waitForTimeout(4500); // the animation settles at about 3.6 s
    await page.screenshot({ path: `${SHOTS}/title-overlay-1440.png` });
    await cont.click();
    await expect(cont).toHaveCount(0);
  });
});

test.describe("titles phone", () => {
  test.use({ viewport: { width: 390, height: 844 } });

  test("the overlay fits a phone with a long title name", async ({ page }) => {
    await open(page, "/home");
    await play(page, "Knight of Discipline", "Reach C-rank overall.");
    const cont = page.locator("[data-continue]");
    await expect(cont).toBeVisible({ timeout: 6000 });
    await page.waitForTimeout(4500); // the animation settles at about 3.6 s
    await page.screenshot({ path: `${SHOTS}/title-overlay-390.png` });
    expect(await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 1)).toBe(false);
    await cont.click();
  });

  test("the Titles window fits a phone", async ({ page }) => {
    await open(page, "/profile");
    await expect(page.getByText("[ TITLES ]")).toBeVisible();
    expect(await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 1)).toBe(false);
  });
});
