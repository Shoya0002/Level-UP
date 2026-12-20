import { expect, test, type Page } from "@playwright/test";
import { API } from "./env";
import { fakeSupabase, newUser, PASSWORD, sql, type FakeUser } from "./auth";

// A small PNG for the avatar upload and its crop step.
const PNG = Buffer.from(
  "iVBORw0KGgoAAAANSUhEUgAAAGQAAABkCAIAAAD/gAIDAAAAWElEQVR42u3QQQEAAAQAMNK/9AqQY1uCs2oyJVKlSpUqVapUqVKlSpUqVapUqVKlSpUqVapUqVKlSpUqVapUqVKlSpUqVapUqVKlSpUqVapUqVKlSpUqVapUqVKlzwNJ4wGBk2eP7wAAAABJRU5ErkJggg==",
  "base64",
);

test.use({ viewport: { width: 1440, height: 900 } });

async function signIn(page: Page, user: FakeUser) {
  await page.getByLabel("Email").fill(user.email);
  await page.getByLabel("Password").fill(PASSWORD);
  await page.getByRole("button", { name: "Sign in", exact: true }).click();
}

async function hold(page: Page, name: string, ms = 1400) {
  const b = page.getByRole("button", { name: `Hold to complete ${name}` });
  const box = (await b.boundingBox())!;
  await page.mouse.move(box.x + box.width / 2, box.y + box.height / 2);
  await page.mouse.down();
  await page.waitForTimeout(ms);
  await page.mouse.up();
}

async function dismissOverlay(page: Page) {
  const cont = page.locator("[data-continue]");
  await expect(cont).toBeAttached({ timeout: 8000 });
  await page.waitForTimeout(3800);
  await cont.click({ force: true });
  await expect(cont).toHaveCount(0);
}

async function onboard(page: Page) {
  await expect(page).toHaveURL(/\/welcome$/, { timeout: 15000 });
  await page.getByRole("link", { name: /INITIALIZE PROFILE/ }).click({ timeout: 10000 });
  await page.getByLabel("Real name").fill("Sung Jin");
  await page.getByLabel("Date of birth").fill("1998-04-12");
  await page.getByRole("radio", { name: "Male", exact: true }).click();
  await page.getByLabel("Weight in kilograms").fill("72");
  await page.getByLabel("Height in centimetres").fill("178");
  await page.getByRole("button", { name: "Register" }).click();
  await expect(page.getByRole("heading", { name: "DOMAIN CONFIGURATION" })).toBeVisible();
  await page.getByRole("button", { name: "Continue" }).click();
  await expect(page.getByRole("heading", { name: "PLAYER CREATION" })).toBeVisible();
  await page.locator('input[type="file"]').setInputFiles({ name: "me.png", mimeType: "image/png", buffer: PNG });
  await page.getByRole("button", { name: "Use photo" }).click();
  await page.getByLabel("Nickname").fill("Shadow");
  await page.getByRole("button", { name: "Enter the system" }).click();
  await expect(page).toHaveURL(/\/home$/, { timeout: 15000 });
}

test("sign in: checks the form, reports a wrong password, asks for email confirmation", async ({ page }) => {
  const user = newUser();
  await fakeSupabase(page, user);
  await page.goto("/home?noboot=1");
  await expect(page).toHaveURL(/\/login$/, { timeout: 15000 }); // not signed in: any screen leads here

  const submit = page.getByRole("button", { name: "Sign in", exact: true });
  await submit.click();
  await expect(page.getByText("ENTER A VALID EMAIL")).toBeVisible();
  await page.getByLabel("Email").fill(user.email);
  await submit.click();
  await expect(page.getByText("ENTER YOUR PASSWORD")).toBeVisible();
  await page.getByLabel("Password").fill("not-the-password");
  await submit.click();
  await expect(page.getByText("WRONG EMAIL OR PASSWORD")).toBeVisible();

  await page.getByRole("tab", { name: "Create account" }).click();
  await page.getByLabel("Password", { exact: true }).fill("short");
  await page.getByRole("button", { name: "Create account", exact: true }).click();
  await expect(page.getByText("PASSWORD NEEDS AT LEAST 8 CHARACTERS")).toBeVisible();
  await page.getByLabel("Password", { exact: true }).fill(PASSWORD);
  await page.getByLabel("Repeat password").fill("something-else-entirely");
  await page.getByRole("button", { name: "Create account", exact: true }).click();
  await expect(page.getByText("THE PASSWORDS DO NOT MATCH")).toBeVisible();
  await page.getByLabel("Repeat password").fill(PASSWORD);
  await page.getByRole("button", { name: "Create account", exact: true }).click();
  await expect(page.getByText(/ACCOUNT CREATED\. WE SENT A LINK/)).toBeVisible();

  await page.getByRole("tab", { name: "Sign in" }).click();
  await page.getByRole("button", { name: "Forgot your password?" }).click();
  await page.getByRole("button", { name: "Send reset link" }).click();
  await expect(page.getByText(/RESET LINK IS ON ITS WAY/)).toBeVisible();
});

test("the whole game on the real server: onboard, play, days pass, reload, offline, sign out", async ({ page }) => {
  test.setTimeout(240000);
  const user = newUser();
  await fakeSupabase(page, user);
  await page.goto("/login?noboot=1");
  await signIn(page, user);
  await onboard(page);

  // the first visit to Home opens the guide; finishing it is saved on the server
  const guide = page.getByRole("dialog", { name: "System guide" });
  await expect(guide).toBeVisible();
  expect(sql(`select guide_seen from players where id = '${user.id}'`)).toBe("f");
  while (await guide.getByRole("button", { name: "Next" }).count()) await guide.getByRole("button", { name: "Next" }).click();
  await guide.getByRole("button", { name: "Enter the system" }).click();
  await expect(guide).toHaveCount(0);
  await expect.poll(() => sql(`select guide_seen from players where id = '${user.id}'`)).toBe("t");

  // what the server stored
  expect(sql(`select nickname || ',' || onboarded || ',' || avatar_id || ',' || (length(avatar_image) > 0) from players where id = '${user.id}'`)).toBe("Shadow,true,up,true");
  expect(sql(`select count(*) from domains where player_id = '${user.id}'`)).toBe("3");
  await expect(page.getByRole("status", { name: /Drachmae balance 0/ })).toBeVisible();

  // a daily quest: it starts tomorrow, so it does not count today
  await page.goto("/quests?noboot=1");
  await page.getByRole("button", { name: "New daily quest" }).first().click();
  await page.getByLabel("Quest name").fill("Morning run");
  await page.getByLabel("Domain").selectOption({ label: "Health" });
  await page.getByRole("radio", { name: "Rank E", exact: true }).click();
  await page.getByRole("button", { name: "Save quest" }).click();
  await expect(page.getByText("Starts tomorrow").first()).toBeVisible();
  expect(sql(`select name || ',' || rank || ',' || starts_tomorrow from daily_quests where player_id = '${user.id}'`)).toBe("Morning run,E,true");

  // the day ends (while the player is away): the quest now counts. Loading the page asks the server, which ends the day.
  sql(`update players set day_ends_at = now() - interval '5 minutes' where id = '${user.id}'`);
  await page.goto("/quests?noboot=1");
  await expect(page.getByRole("button", { name: "Hold to complete Morning run" })).toBeVisible();
  await hold(page, "Morning run");
  await dismissOverlay(page);
  await expect(page.getByRole("status", { name: /Drachmae balance 6/ })).toBeVisible();
  expect(sql(`select drachmae from players where id = '${user.id}'`)).toBe("6");
  expect(sql(`select xp from domains where player_id = '${user.id}' and name = 'Health'`)).toBe("15");

  // a reload keeps everything
  await page.reload();
  await expect(page.getByRole("status", { name: /Drachmae balance 6/ })).toBeVisible();
  await expect(page.getByText("0 PENDING  ·  1 DONE")).toBeVisible();

  // two days pass: the first was perfect, the second was failed. The reports queue up, oldest first.
  sql(`update players set day_ends_at = now() - interval '25 hours' where id = '${user.id}'`);
  await page.goto("/home?noboot=1");
  const report = page.getByRole("dialog", { name: "Daily report" });
  await expect(report).toBeVisible({ timeout: 15000 });
  await expect(report.getByText("ALL QUESTS COMPLETED")).toBeVisible();
  expect(sql(`select count(*) from pending_reports where player_id = '${user.id}'`)).toBe("2");
  expect(sql(`select count(*) from xp_log where player_id = '${user.id}' and source = 'penalty'`)).toBe("1");
  expect(sql(`select xp from domains where player_id = '${user.id}' and name = 'Health'`)).toBe("0"); // +15, then −15
  await report.getByRole("button", { name: "Acknowledge" }).click();
  await expect(report.getByText("ALL QUESTS FAILED")).toBeVisible();
  await page.waitForTimeout(3000); // the report's own entrance animation
  await report.getByRole("button", { name: "Acknowledge" }).click();
  await expect(report).toHaveCount(0);
  await expect.poll(() => sql(`select count(*) from pending_reports where player_id = '${user.id}'`)).toBe("0");
  // the perfect day also earned the first title: its overlay plays after the reports, and the server stored it
  await expect(page.getByText("TITLE ACQUIRED")).toBeVisible({ timeout: 10000 });
  await expect(page.getByText("AWAKENED")).toBeVisible();
  expect(sql(`select title_key from titles_earned where player_id = '${user.id}'`)).toBe("awakened");
  await dismissOverlay(page);
  await page.reload();
  await expect(page.getByRole("status", { name: /Drachmae balance 6/ })).toBeVisible();
  await expect(page.getByRole("dialog", { name: "Daily report" })).toHaveCount(0);

  // the title is on Profile; equipping it is saved on the server and shown under the nickname on Home
  await page.goto("/profile?noboot=1");
  await page.getByRole("button", { name: /Awakened/ }).click();
  await expect(page.getByTestId("equipped-title")).toHaveText("Awakened");
  await expect.poll(() => sql(`select equipped_title from players where id = '${user.id}'`)).toBe("awakened");
  await page.goto("/home?noboot=1");
  await expect(page.getByTestId("equipped-title")).toHaveText("Awakened");

  // the server goes away: the app says so, keeps retrying, and recovers by itself
  await page.route(`${API}/**`, (route) => route.abort("connectionrefused"));
  await page.evaluate(() => document.dispatchEvent(new Event("visibilitychange")));
  await expect(page.getByText("SYSTEM OFFLINE. RETRYING…")).toBeVisible({ timeout: 10000 });
  await page.unroute(`${API}/**`);
  await expect(page.getByText("SYSTEM OFFLINE. RETRYING…")).toHaveCount(0, { timeout: 15000 });

  // an action the server refuses is shown, and the state is not changed (this server has no Supabase service key)
  await page.goto("/profile?noboot=1");
  await page.getByRole("button", { name: "Delete account" }).first().click();
  await page.getByLabel("Type DELETE to confirm").fill("DELETE");
  await page.getByRole("button", { name: "Delete account" }).last().click();
  await expect(page.getByText(/ACCOUNT DELETION IS NOT SET UP ON THIS SERVER/)).toBeVisible();
  expect(sql(`select count(*) from players where id = '${user.id}'`)).toBe("1");
  await page.getByRole("button", { name: "Cancel" }).click();

  // sign out, sign in again: the progress is still there
  await page.getByRole("button", { name: "Sign out" }).click();
  await expect(page).toHaveURL(/\/login$/, { timeout: 10000 });
  await signIn(page, user);
  await expect(page).toHaveURL(/\/home$/, { timeout: 15000 });
  await expect(page.getByRole("status", { name: /Drachmae balance 6/ })).toBeVisible();
});
