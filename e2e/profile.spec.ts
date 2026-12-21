import { expect, test, type Page } from "@playwright/test";
import { readFileSync } from "node:fs";

const SHOTS = "test-results/shots";
async function open(page: Page, path: string, scenario?: string) {
  await page.goto(`${path}${path.includes("?") ? "&" : "?"}noboot=1`);
  if (scenario) await page.getByRole("button", { name: scenario, exact: true }).click();
}
const overall = (page: Page) => page.getByRole("status", { name: /Overall level/ });

test.describe("profile desktop", () => {
  test.use({ viewport: { width: 1440, height: 1500 } });

  test("renders every window", async ({ page }) => {
    await open(page, "/profile", "Default");
    for (const t of ["PLAYER", "PERSONAL DETAILS", "DOMAINS", "NOTIFICATIONS AND DAY", "YOUR DATA", "DANGER ZONE", "ABOUT"]) await expect(page.getByText(`[ ${t} ]`)).toBeVisible();
    await expect(page.getByLabel("Nickname")).toHaveValue("Shoya");
    await expect(page.getByText("LEVELUP — V0.1 (LOCAL BUILD)")).toBeVisible();
    await expect(page.getByRole("button", { name: "Export", exact: true })).toBeDisabled();
    await expect(page.getByText("Coming soon")).toBeVisible();
    await page.waitForTimeout(600);
    await page.screenshot({ path: `${SHOTS}/profile-1440.png` });
  });

  test("identity: save is disabled until a valid change; validation matches onboarding", async ({ page }) => {
    await open(page, "/profile", "Default");
    const save = page.getByRole("button", { name: "Save changes" });
    await expect(save).toBeDisabled();
    await page.getByLabel("Nickname").fill("");
    await expect(page.getByText("ENTER A NICKNAME")).toBeVisible();
    await expect(save).toBeDisabled();
    await page.getByLabel("Body weight").fill("5");
    await expect(page.getByText("ENTER 20 TO 400 KG")).toBeVisible();
    await page.screenshot({ path: `${SHOTS}/profile-errors-1440.png` });
    await page.getByLabel("Nickname").fill("Nightwalker");
    await page.getByLabel("Body weight").fill("70");
    await expect(save).toBeEnabled();
    await save.click();
    await expect(page.getByRole("status").filter({ hasText: "SAVED" })).toBeVisible();
    await expect(save).toBeDisabled();
    // the new name is the player's name on Home
    await page.getByRole("link", { name: "Home", exact: true }).click();
    await expect(page.getByRole("heading", { name: "Nightwalker" })).toBeVisible();
  });

  test("change avatar: preset, saved", async ({ page }) => {
    await open(page, "/profile", "Default");
    await page.getByRole("button", { name: "Change avatar" }).click();
    const dlg = page.getByRole("dialog", { name: "Change avatar" });
    await dlg.getByRole("button", { name: "Avatar 03" }).click();
    await expect(dlg.getByRole("button", { name: "Avatar 03" })).toHaveAttribute("aria-pressed", "true");
    await dlg.getByRole("button", { name: "Done" }).click();
    await expect(page.getByRole("button", { name: "Save changes" })).toBeEnabled();
    await page.getByRole("button", { name: "Save changes" }).click();
    const avatarId = await page.evaluate(() => (window as unknown as { __lu: { getState: () => { game: { player: { avatarId: string } } } } }).__lu.getState().game.player.avatarId);
    expect(avatarId).toBe("3");
  });

  test("reweighting a domain does not move the overall level (it has its own XP)", async ({ page }) => {
    await open(page, "/profile", "Default");
    await expect(overall(page)).toHaveText("14");
    // Creativity (level 7) gets the maximum weight: scheduled for the day end, the overall level stays
    await page.getByRole("radiogroup", { name: /^Creativity weight/ }).getByRole("radio", { name: "Weight 10" }).click();
    await expect(page.getByRole("button", { name: "Cancel the scheduled change for Creativity" })).toBeVisible();
    await expect(overall(page)).toHaveText("14");
    await page.getByRole("radiogroup", { name: /^Creativity weight/ }).getByRole("radio", { name: "Weight 3" }).click();
    await expect(overall(page)).toHaveText("14");
  });

  test("add a domain: duplicates are refused", async ({ page }) => {
    await open(page, "/profile", "Default");
    await page.getByLabel("New domain").fill("fitness");
    await expect(page.getByText("THAT DOMAIN ALREADY EXISTS")).toBeVisible();
    await expect(page.getByRole("button", { name: "Add domain" })).toBeDisabled();
    await page.getByLabel("New domain").fill("Social");
    await page.getByRole("button", { name: "Add domain" }).click();
    await expect(page.getByRole("radiogroup", { name: /^Social weight 5 of 10/ })).toBeVisible();
    await page.getByRole("link", { name: "Quests", exact: true }).click();
  });

  test("delete a domain: confirmation lists what is wiped, then its history is gone from Stats", async ({ page }) => {
    await open(page, "/profile", "Default");
    await page.getByRole("button", { name: "Delete Finance" }).click();
    const dlg = page.getByRole("alertdialog", { name: "Delete domain" });
    await expect(dlg.getByText("Its special quest log entries")).toBeVisible();
    await page.screenshot({ path: `${SHOTS}/profile-deldomain-1440.png` });
    await dlg.getByRole("button", { name: "Cancel" }).click();
    await expect(page.getByRole("radiogroup", { name: /^Finance weight/ })).toBeVisible();
    await page.getByRole("button", { name: "Delete Finance" }).click();
    await page.getByRole("alertdialog").getByRole("button", { name: "Schedule deletion" }).click();
    // deleting is scheduled for the day end: the row stays, marked, with a way back
    await expect(page.getByText("DELETES AT THE NEXT DAY END")).toBeVisible();
    await expect(page.getByRole("button", { name: "Cancel the scheduled change for Finance" })).toBeVisible();
    await page.evaluate(() => {
      const lu = (window as unknown as { __lu: { getState: () => { runEndDay: () => void }; setState: (s: object) => void } }).__lu;
      lu.getState().runEndDay(); // the day ends: the scheduled deletion lands
      lu.setState({ queue: [] }); // skip the overlays this day end would play
    });
    await expect(page.getByRole("radiogroup", { name: /^Finance weight/ })).toHaveCount(0);
    await page.getByRole("link", { name: "Stats", exact: true }).click();
    await expect(page.getByRole("button", { name: /^Finance level/i })).toHaveCount(0);
    await expect(page.getByText("SAVE 1,000 DRACHMAE")).toHaveCount(0);
  });

  test("the last domain can not be deleted", async ({ page }) => {
    await open(page, "/profile", "Default");
    await page.evaluate(() => {
      const lu = (window as unknown as { __lu: { getState: () => { patch: (f: (g: { domains: unknown[] }) => unknown) => void } } }).__lu;
      lu.getState().patch((g) => ({ ...g, domains: [g.domains[0]] }));
    });
    await expect(page.getByRole("button", { name: /^Delete Fitness/ })).toBeDisabled();
    await expect(page.getByText("AT LEAST ONE DOMAIN IS REQUIRED")).toBeVisible();
  });

  test("day end: change applies from tomorrow; locked in the last hour", async ({ page }) => {
    await open(page, "/profile", "Default");
    const sel = page.getByLabel("Day ends at");
    await expect(sel).toHaveValue("00:00");
    await sel.selectOption("22:00");
    await expect(page.getByText("Starts with tomorrow: 10:00 PM.")).toBeVisible();
    // today's deadline did not move
    const before = await page.evaluate(() => (window as unknown as { __lu: { getState: () => { game: { dayEndsAt: number } } } }).__lu.getState().game.dayEndsAt);
    expect(before).toBeGreaterThan(Date.now());
    await open(page, "/profile", "XP at risk (amber)"); // 64 minutes left: still free
    await expect(page.getByLabel("Day ends at")).toBeEnabled();
    await page.evaluate(() => {
      const lu = (window as unknown as { __lu: { getState: () => { patch: (f: (g: { dayEndsAt: number }) => unknown) => void } } }).__lu;
      lu.getState().patch((g) => ({ ...g, dayEndsAt: Date.now() + 42 * 60_000 }));
    });
    await expect(page.getByLabel("Day ends at")).toBeDisabled();
    await expect(page.getByText(/LOCKED. YOUR DAY ENDS IN 4[123] MIN/)).toBeVisible();
    await page.screenshot({ path: `${SHOTS}/profile-locked-1440.png` });
  });

  test("notifications: permission states", async ({ page }) => {
    await page.addInitScript(() => {
      (window as unknown as { Notification: unknown }).Notification = Object.assign(function () {}, { permission: "default", requestPermission: async () => { (window as unknown as { Notification: { permission: string } }).Notification.permission = "granted"; return "granted"; } });
    });
    await open(page, "/profile", "Default");
    await expect(page.getByRole("switch", { name: "Quest reminders" })).toBeDisabled();
    await expect(page.getByText("Your browser asks for permission first.")).toBeVisible();
    await page.getByRole("button", { name: "Enable notifications" }).click();
    await expect(page.getByText("Allowed")).toBeVisible();
    const sw = page.getByRole("switch", { name: "Quest reminders" });
    await expect(sw).toBeEnabled();
    await sw.click();
    await expect(sw).toHaveAttribute("aria-checked", "true");
  });

  test("notifications: blocked shows why", async ({ page }) => {
    await page.addInitScript(() => { (window as unknown as { Notification: unknown }).Notification = Object.assign(function () {}, { permission: "denied", requestPermission: async () => "denied" }); });
    await open(page, "/profile", "Default");
    await expect(page.getByText("Blocked in your browser.")).toBeVisible();
    await expect(page.getByRole("switch", { name: "Warnings" })).toBeDisabled();
  });

  test("back up downloads a JSON file with the session", async ({ page }) => {
    await open(page, "/profile", "Default");
    const [dl] = await Promise.all([page.waitForEvent("download"), page.getByRole("button", { name: "Back up now" }).click()]);
    expect(dl.suggestedFilename()).toMatch(/^levelup-backup-\d{4}-\d{2}-\d{2}\.json$/);
    const json = JSON.parse(readFileSync((await dl.path())!, "utf8"));
    expect(json.app).toBe("LevelUp");
    expect(json.domains).toHaveLength(6);
    expect(json.history.days.length).toBeGreaterThan(50);
    await expect(page.getByText("BACKUP SAVED")).toBeVisible();
    await expect(page.getByText(/LAST BACKUP:\s*Today,/)).toBeVisible();
  });

  test("delete account: needs DELETE typed, then wipes the session and returns to Welcome", async ({ page }) => {
    await open(page, "/profile", "Default");
    await page.getByRole("button", { name: "Delete account" }).click();
    const dlg = page.getByRole("alertdialog", { name: "Delete account" });
    const go = dlg.getByRole("button", { name: "Delete account" });
    await expect(go).toBeDisabled();
    await dlg.getByLabel("Type DELETE to confirm").fill("delet");
    await expect(go).toBeDisabled();
    await page.screenshot({ path: `${SHOTS}/profile-delaccount-1440.png` });
    await dlg.getByLabel("Type DELETE to confirm").fill("DELETE");
    await expect(go).toBeEnabled();
    await go.click();
    await expect(page.getByText("ACCOUNT DELETED. RETURNING TO WELCOME.")).toBeVisible();
    await expect(page).toHaveURL(/\/welcome/, { timeout: 6000 });
  });

  test("Esc cancels a dialog and gives focus back", async ({ page }) => {
    await open(page, "/profile", "Default");
    const trigger = page.getByRole("button", { name: "Delete account" });
    await trigger.click();
    await page.keyboard.press("Escape");
    await expect(page.getByRole("alertdialog")).toHaveCount(0);
    await expect(trigger).toBeFocused();
  });

  test("terms open in a sheet", async ({ page }) => {
    await open(page, "/profile", "Default");
    await page.getByRole("button", { name: "Terms and conditions" }).click();
    await expect(page.getByRole("dialog", { name: "Terms and conditions" })).toBeVisible();
  });
});

test.describe("profile phone", () => {
  test.use({ viewport: { width: 390, height: 844 } });

  test("one column, no sideways scroll, dialogs fit", async ({ page }) => {
    await open(page, "/profile", "Default");
    await page.waitForTimeout(600);
    expect(await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 1)).toBe(false);
    await page.screenshot({ path: `${SHOTS}/profile-390.png`, fullPage: true });
    await page.getByRole("button", { name: "Delete Studies" }).click();
    const dlg = page.getByRole("alertdialog", { name: "Delete domain" });
    await expect(dlg).toBeVisible();
    const b = await dlg.boundingBox();
    expect(b!.x).toBeGreaterThanOrEqual(0);
    expect(b!.x + b!.width).toBeLessThanOrEqual(390);
    await page.screenshot({ path: `${SHOTS}/profile-deldomain-390.png` });
    await page.keyboard.press("Escape");
    await page.getByRole("button", { name: "Delete account" }).click();
    await page.screenshot({ path: `${SHOTS}/profile-delaccount-390.png` });
  });
});
