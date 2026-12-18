import { expect, test, type Page } from "@playwright/test";

const SHOTS = "test-results/shots";
async function open(page: Page, path: string, scenario?: string) {
  await page.goto(`${path}${path.includes("?") ? "&" : "?"}noboot=1`);
  if (scenario) await page.getByRole("button", { name: scenario, exact: true }).click();
}
async function hold(page: Page, name: string, ms = 1400) {
  const b = page.getByRole("button", { name: `Hold to complete ${name}` });
  const box = (await b.boundingBox())!;
  await page.mouse.move(box.x + box.width / 2, box.y + box.height / 2);
  await page.mouse.down();
  await page.waitForTimeout(ms);
  await page.mouse.up();
}
const cont = (page: Page) => page.locator("[data-continue]");
async function dismiss(page: Page) {
  await expect(cont(page)).toBeAttached({ timeout: 6000 });
  await page.waitForTimeout(3800);
  await cont(page).click({ force: true });
  await expect(cont(page)).toHaveCount(0);
}

test.describe("quests desktop", () => {
  test.use({ viewport: { width: 1440, height: 900 } });

  test("daily list, detail and completing from here", async ({ page }) => {
    await open(page, "/quests", "Default");
    await expect(page.getByText("3 PENDING  ·  1 DONE")).toBeVisible();
    await expect(page.getByRole("heading", { name: "Morning workout" })).toBeVisible(); // detail of the next quest
    await page.getByRole("button", { name: /^E Inbox zero/ }).click();
    await expect(page.getByRole("heading", { name: "Inbox zero" })).toBeVisible();
    await expect(page.getByText("Completed today.")).toBeVisible();
    await page.waitForTimeout(900);
    await page.screenshot({ path: `${SHOTS}/quests-daily-1440.png` });
    await hold(page, "Budget review");
    await dismiss(page);
    await expect(page.getByText("2 PENDING  ·  2 DONE")).toBeVisible();
  });

  test("new daily quest: validation, system values, starts tomorrow", async ({ page }) => {
    await open(page, "/quests", "Default");
    await page.getByRole("button", { name: "New daily quest" }).first().click();
    const save = page.getByRole("button", { name: "Save quest" });
    await expect(save).toBeDisabled();
    await page.getByLabel("Quest name").fill("M");
    await expect(page.getByText("NAME IS TOO SHORT")).toBeVisible();
    await page.getByLabel("Quest name").fill("Meditate 10 minutes");
    // each domain has its own rank, so the domain comes first: Mindfulness is level 12 (Warrior), which opens E, D and C
    await page.getByLabel("Domain").selectOption({ label: "Mindfulness" });
    await page.getByRole("radio", { name: "E" }).click();
    const dlg = page.getByRole("dialog");
    await expect(dlg.getByText("+15 XP")).toBeVisible();
    await expect(dlg.getByText("−15 XP IF FAILED")).toBeVisible();
    await page.waitForTimeout(400);
    await page.screenshot({ path: `${SHOTS}/quests-daily-form-1440.png` });
    await expect(save).toBeEnabled();
    await save.click();
    await expect(page.getByRole("button", { name: /^E Meditate 10 minutes/ })).toBeVisible();
    await expect(page.getByRole("heading", { name: "Meditate 10 minutes" })).toBeVisible();
    await expect(page.getByText("Starts tomorrow").first()).toBeVisible();
    await expect(page.getByRole("button", { name: "Hold to complete Meditate 10 minutes" })).toHaveCount(0);
    // Home does not count it today
    await page.goto("/home?noboot=1");
  });

  test("empty daily state", async ({ page }) => {
    await open(page, "/quests", "No quests");
    await expect(page.getByText("No daily quests yet")).toBeVisible();
  });

  test("special: contract, accept, abandon, complete with chest", async ({ page }) => {
    await open(page, "/quests?tab=special", "Default");
    await expect(page.getByText("2 ACTIVE  ·  1 INACTIVE")).toBeVisible();
    await page.waitForTimeout(900);
    await page.screenshot({ path: `${SHOTS}/quests-special-1440.png` });
    // accept the inactive one through the contract
    await page.getByRole("button", { name: "Accept", exact: true }).click();
    await expect(page.getByRole("dialog", { name: "Special quest contract" })).toBeVisible();
    await expect(page.getByText("Failure will damage progression.")).toBeVisible();
    await page.screenshot({ path: `${SHOTS}/quests-contract-1440.png` });
    await page.getByRole("button", { name: "Cancel" }).click();
    await expect(page.getByText("2 ACTIVE  ·  1 INACTIVE")).toBeVisible();
    await page.getByRole("button", { name: "Accept", exact: true }).click();
    await page.getByRole("button", { name: "Accept quest" }).click();
    await expect(page.getByText("3 ACTIVE  ·  0 INACTIVE")).toBeVisible();
    // abandon asks first, Keep is the default
    await page.getByRole("button", { name: "Abandon", exact: true }).first().click();
    await expect(page.getByRole("button", { name: "Keep quest" })).toBeFocused();
    await page.screenshot({ path: `${SHOTS}/quests-abandon-1440.png` });
    await page.keyboard.press("Escape");
    await expect(page.getByText("3 ACTIVE  ·  0 INACTIVE")).toBeVisible();
    // complete -> chest overlay
    await page.getByRole("button", { name: "Complete", exact: true }).first().click();
    await expect(cont(page)).toBeAttached({ timeout: 6000 });
    await page.waitForTimeout(4200);
    await page.screenshot({ path: `${SHOTS}/overlay-chest-1440.png` });
    await cont(page).click({ force: true });
    await expect(page.getByText("2 ACTIVE  ·  0 INACTIVE")).toBeVisible();
  });

  test("special: abandoning applies the penalty and removes it from the list", async ({ page }) => {
    await open(page, "/quests?tab=special", "Default");
    await page.getByRole("button", { name: "Abandon", exact: true }).first().click();
    await page.getByRole("button", { name: "Abandon quest" }).click();
    await expect(page.getByText("1 ACTIVE  ·  1 INACTIVE")).toBeVisible();
  });

  test("special: form locks B, A, S and marks C as a challenge", async ({ page }) => {
    await open(page, "/quests?tab=special", "Default");
    await page.getByRole("button", { name: "New special quest" }).first().click();
    // nothing is open until a domain is chosen: each domain has its own rank
    for (const r of ["E", "C", "B"]) await expect(page.getByRole("button", { name: `Rank ${r}, locked` })).toBeDisabled();
    // Fitness is level 15 (Warrior): E, D open, C is the challenge, B, A, S locked
    await page.getByLabel("Domain").selectOption({ label: "Fitness" });
    for (const r of ["B", "A", "S"]) await expect(page.getByRole("button", { name: `Rank ${r}, locked` })).toBeDisabled();
    await page.getByRole("button", { name: "Rank C", exact: true }).click();
    await expect(page.getByText("Challenge · one above your rank")).toBeVisible();
    await expect(page.getByRole("dialog").getByText("+500 XP")).toBeVisible();
    await page.getByLabel("Quest name").fill("Ship the app");
    await page.getByLabel("Domain").selectOption({ label: "Career" }); // level 18 (Knight): C is open to it, so it stays chosen
    await page.getByLabel("Duration").selectOption({ label: "14 days" });
    await page.waitForTimeout(400);
    await page.screenshot({ path: `${SHOTS}/quests-special-form-1440.png` });
    await page.getByRole("button", { name: "Save quest" }).click();
    await expect(page.getByText("Ship the app", { exact: true })).toBeVisible();
    await expect(page.getByText("2 ACTIVE  ·  2 INACTIVE")).toBeVisible();
  });

  test("special: overdue and empty states", async ({ page }) => {
    await open(page, "/quests?tab=special", "Special overdue");
    await expect(page.getByText("EXPIRED  ·  PENALTY APPLIED")).toBeVisible();
    await expect(page.getByText("Overdue", { exact: true })).toBeVisible();
    await page.waitForTimeout(900);
    await page.screenshot({ path: `${SHOTS}/quests-special-overdue-1440.png` });
    await page.getByRole("button", { name: "No quests", exact: true }).click();
    await expect(page.getByText("No special quests")).toBeVisible();
  });

  test("rank up and rank down overlays play", async ({ page }) => {
    await open(page, "/home", "Default");
    for (const [type, from, to, shot] of [["rankUp", "D", "C", "rankup"], ["rankDown", "C", "D", "rankdown"]] as const) {
      await page.evaluate(([t, f, o]) => (window as unknown as { __lu: { setState: (s: unknown) => void } }).__lu.setState({ queue: [{ type: t, from: f, to: o }] }), [type, from, to]);
      await expect(cont(page)).toBeAttached({ timeout: 6000 });
      await page.waitForTimeout(5200);
      await page.screenshot({ path: `${SHOTS}/overlay-${shot}-1440.png` });
      await cont(page).click({ force: true });
      await expect(cont(page)).toHaveCount(0);
    }
  });
});

test.describe("quests phone", () => {
  test.use({ viewport: { width: 390, height: 844 } });
  test("rows stack, detail and form open as bottom sheets", async ({ page }) => {
    await open(page, "/quests", "Default");
    await page.waitForTimeout(900);
    await page.screenshot({ path: `${SHOTS}/quests-daily-390.png` });
    await page.getByRole("button", { name: /^D Read 20 pages/ }).click();
    await expect(page.getByRole("dialog", { name: "Quest detail" })).toBeVisible();
    await page.waitForTimeout(300);
    await page.screenshot({ path: `${SHOTS}/quests-daily-detail-390.png` });
    await page.keyboard.press("Escape");
    await page.getByRole("button", { name: "New daily quest" }).first().click();
    await expect(page.getByRole("dialog", { name: "New daily quest" })).toBeVisible();
    await page.waitForTimeout(300);
    await page.screenshot({ path: `${SHOTS}/quests-daily-form-390.png` });
    await page.keyboard.press("Escape");
    await page.getByRole("tab", { name: "Special" }).click();
    await page.waitForTimeout(900);
    await page.screenshot({ path: `${SHOTS}/quests-special-390.png` });
  });
});
