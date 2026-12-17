import { expect, test } from "@playwright/test";

// Real browsers block sound until the first click or key press. Boot must start the audio engine,
// tell the player, and unlock on the first gesture.
test("boot asks for a click while sound is blocked, then unlocks", async ({ browser }) => {
  const ctx = await browser.newContext();
  const page = await ctx.newPage();
  // simulate the autoplay block: a context that stays suspended until resume() is called from a gesture
  await page.addInitScript(() => {
    const Orig = window.AudioContext;
    let allowed = false;
    window.addEventListener("pointerdown", () => { allowed = true; }, true);
    window.addEventListener("keydown", () => { allowed = true; }, true);
    class Blocked extends Orig {
      constructor() { super(); void super.suspend(); }
      resume() { return allowed ? super.resume() : Promise.resolve(); }
    }
    (window as unknown as { AudioContext: unknown }).AudioContext = Blocked;
  });
  await page.goto("/");
  const hint = page.getByText("CLICK OR PRESS ANY KEY FOR SOUND");
  await expect(hint).toBeVisible({ timeout: 3000 });
  await page.mouse.click(300, 300);
  await expect(hint).toHaveCount(0);
  await ctx.close();
});

test("no hint when sound is muted", async ({ page }) => {
  await page.goto("/");
  await page.getByRole("button", { name: "Mute sound" }).click();
  await expect(page.getByText("CLICK OR PRESS ANY KEY FOR SOUND")).toHaveCount(0);
});
