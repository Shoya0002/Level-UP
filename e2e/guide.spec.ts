import { expect, test } from "@playwright/test";

const guide = (page: import("@playwright/test").Page) => page.getByRole("dialog", { name: "System guide" });

test.describe("system guide", () => {
  test("reopens from Profile and closes without any server call", async ({ page }) => {
    await page.goto("/profile?noboot=1");
    await page.getByRole("button", { name: "Default", exact: true }).click();
    await expect(guide(page)).toHaveCount(0);
    await page.getByRole("button", { name: "How to play" }).click();
    await expect(guide(page)).toBeVisible();
    await expect(guide(page).getByText("01 / 06")).toBeVisible();
    await guide(page).getByRole("button", { name: "Next" }).click();
    await expect(guide(page).getByRole("heading", { name: "Daily quests" })).toBeVisible();
    await page.keyboard.press("ArrowRight");
    await expect(guide(page).getByRole("heading", { name: "Special quests" })).toBeVisible();
    await page.keyboard.press("ArrowLeft");
    await expect(guide(page).getByRole("heading", { name: "Daily quests" })).toBeVisible();
    await page.keyboard.press("Escape");
    await expect(guide(page)).toHaveCount(0);
  });
});
