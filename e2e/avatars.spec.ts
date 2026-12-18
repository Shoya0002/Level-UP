import { expect, test } from "@playwright/test";

const SHOTS = "test-results/shots";

test.use({ viewport: { width: 1440, height: 1000 } });

test("the seven avatar pictures load, show in the picker and on the player", async ({ page }) => {
  await page.goto("/profile?noboot=1");
  await page.getByRole("button", { name: "Default", exact: true }).click();
  await page.waitForTimeout(400);
  await page.getByRole("button", { name: "Change avatar" }).click();
  const dlg = page.getByRole("dialog", { name: "Change avatar" });
  const imgs = dlg.locator('img[src^="/avatars/"]');
  await expect(imgs).toHaveCount(7);
  await expect.poll(() => imgs.evaluateAll((els) => els.every((e) => (e as HTMLImageElement).complete && (e as HTMLImageElement).naturalWidth === 384))).toBe(true);
  await dlg.getByRole("button", { name: "Avatar 04" }).click();
  await page.screenshot({ path: `${SHOTS}/avatars-picker.png` });
  await dlg.getByRole("button", { name: "Done" }).click();
  // the chosen picture is the one drawn in the Player window
  await expect(page.locator('.pf-av image[href="/avatars/4.webp"]')).toHaveCount(1);
  await page.screenshot({ path: `${SHOTS}/avatars-profile.png` });
  await page.goto("/home?noboot=1");
  await page.getByRole("button", { name: "Default", exact: true }).click();
  await expect(page.locator('.hm-id image[href="/avatars/1.webp"]')).toHaveCount(1);
  await page.screenshot({ path: `${SHOTS}/avatars-home.png` });
});
