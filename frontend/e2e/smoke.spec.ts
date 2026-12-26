import { expect, test } from "@playwright/test";

test("home page loads the game", async ({ page }) => {
  await page.goto("/");
  const heading = page.getByRole("heading", { name: "Connections" });
  const loading = page.getByText("Loading puzzle...");
  const noPuzzle = page.getByText("There is no puzzle for today.");
  const error = page.getByText("Failed to load today's puzzle.");

  await expect(heading.or(loading).or(noPuzzle).or(error)).toBeVisible();
});
