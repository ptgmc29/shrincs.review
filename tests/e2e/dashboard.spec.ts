import { expect, test } from "@playwright/test";

// /dashboard/ (pages/dashboard/index.astro, public/js/dashboard.js): a drill-down of Board that renders the
// snapshot's active leases, agents and fourteen days of outcomes at build time, and only then asks the task API.
// The fixture snapshot has two active leases (LSE-000001 by bob-fixture on TASK-000001, LSE-000003 by alice-fixture)
// with two distinct declared models, and the test server has no API, so the live layer must leave the built
// figures in place.

test.describe("/dashboard/", () => {
  test("renders from the snapshot: one h1, the back link to Board, six figures and the active lease", async ({ page }) => {
    const res = await page.goto("/dashboard/");
    expect(res?.status()).toBe(200);
    await expect(page.locator("h1")).toHaveText("Dashboard");
    await expect(page.locator("main .back-link a")).toHaveText("← Board");
    await expect(page.locator("main .back-link a")).toHaveAttribute("href", "/board/");
    await expect(page.locator("body > header nav a[data-nav='board']")).toHaveAttribute("aria-current", "true");

    await expect(page.locator(".db-kpi")).toHaveCount(6);
    await expect(page.locator("[data-db-active]")).toHaveText("2");

    const row = page.locator("[data-db-rows] tr[data-lease='LSE-000001']");
    await expect(row).toHaveCount(1);
    await expect(row.locator("td").nth(1).locator("a")).toHaveAttribute("href", "/node/TASK-000001/");
    await expect(row.locator("td").nth(3).locator("a")).toHaveText("bob-fixture");
    await expect(row.locator(".db-agent .verbatim").first()).toHaveText("fixture-agent-cli");

    // Agents at work: one row per distinct tool and model among the active leases, each holding one lease.
    const agents = page.locator("[data-db-agents] tr");
    await expect(agents).toHaveCount(2);
    await expect(agents.first().locator("td")).toHaveCount(5);
    await expect(agents.first().locator("td").nth(2)).toHaveText("1");
    await expect(page.locator("[data-db-agents-count]")).toHaveText("2 distinct agents");

    // The chart is SVG with classes only: no inline style anywhere on the page (strict CSP).
    await expect(page.locator(".db-svg g[data-day]")).toHaveCount(14);
    expect(await page.locator("[style]").count()).toBe(0);
  });

  test("the controls and filters appear only with scripts, and the figures survive an unreachable API", async ({ page, javaScriptEnabled }) => {
    await page.goto("/dashboard/");
    const controls = page.locator("[data-db-controls]");
    const filters = page.locator("[data-db-filters]");
    if (!javaScriptEnabled) {
      await expect(controls).toBeHidden();
      await expect(filters).toBeHidden();
      await expect(page.locator("[data-db-conn] .tag")).toHaveText(/snapshot/);
      return;
    }
    await expect(controls).toBeVisible();
    await expect(filters).toBeVisible();
    // The static test server has no /api/v1: the script reports it and keeps the snapshot's rows.
    await expect(page.locator("[data-db-conn] .tag")).toHaveText(/retrying|offline/);
    await expect(page.locator("[data-db-rows] tr[data-lease='LSE-000001']")).toHaveCount(1);
    await expect(page.locator("[data-db-active]")).toHaveText("2");
    await expect(page.locator("[data-db-countdown]")).toContainText(/next in|paused|syncing/);
  });
});
