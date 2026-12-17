import { expect, test } from "@playwright/test";

const SIZES = [
  { name: "desktop", width: 1440, height: 900 },
  { name: "phone", width: 390, height: 844 },
];

for (const s of SIZES) {
  test.describe(s.name, () => {
    test.use({ viewport: { width: s.width, height: s.height } });

    test("shell: top bar, tabs, balance, mute", async ({ page }) => {
      await page.goto("/home?noboot=1");
      const nav = page.getByRole("navigation", { name: "Main" });
      await expect(nav.getByRole("link")).toHaveCount(5);
      await expect(nav.getByRole("link", { name: "Home" })).toHaveAttribute("aria-current", "page");
      await expect(page.getByRole("status", { name: /Drachmae balance 1,240/ })).toBeVisible();

      const mute = page.getByRole("button", { name: /mute sound/i });
      await expect(mute).toHaveAttribute("aria-pressed", "false"); // starts unmuted
      await mute.click();
      await expect(page.getByRole("button", { name: "Unmute sound" })).toHaveAttribute("aria-pressed", "true");

      await nav.getByRole("link", { name: "Quests" }).click();
      await expect(page).toHaveURL(/\/quests$/);
      await expect(nav.getByRole("link", { name: "Quests" })).toHaveAttribute("aria-current", "page");
      await page.screenshot({ path: `test-results/shell-${s.name}.png` });
    });

    test("scenario switcher: new player is sent to Welcome, default returns Home", async ({ page }) => {
      await page.goto("/home?noboot=1");
      await page.getByRole("button", { name: "New player" }).click();
      await expect(page).toHaveURL(/\/welcome$/);
      await page.getByRole("button", { name: "Default" }).click();
      await expect(page).toHaveURL(/\/home$/);
      await expect(page.getByRole("status", { name: /Drachmae balance 1,240/ })).toBeVisible();
    });
  });
}

test("background canvas draws (not blank)", async ({ page }) => {
  await page.setViewportSize({ width: 1440, height: 900 });
  await page.goto("/home?noboot=1");
  await page.waitForTimeout(1200);
  const nonEmpty = await page.evaluate(() => {
    const cv = document.querySelector(".shell-bg canvas") as HTMLCanvasElement;
    const d = cv.getContext("2d")!.getImageData(0, 0, cv.width, cv.height).data;
    let n = 0;
    for (let i = 3; i < d.length; i += 4 * 97) if (d[i] > 0) n++;
    return n;
  });
  expect(nonEmpty).toBeGreaterThan(50);
});
