// Playwright gate: matrix UI-change only; backend = fast API smoke.
// UI_CHANGED=1 (templates/CSS/frontend JS) runs mobile/desktop x
// light/dark. Otherwise single desktop-light smoke (API/integration).
// With STAGING_URL set it smoke-tests that URL (unchanged behaviour).
// Without it, it exercises the example-search local fixture instead of
// skipping, so CI always proves the instant search/filter works.
import { mkdirSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const targetUrl = process.env.STAGING_URL || "";
const fixturePath = resolve(
  dirname(fileURLToPath(import.meta.url)),
  "../wp-content/plugins/example-search/fixture.html",
);
const allViews = [
  { name: "desktop-light", width: 1440, height: 900, scheme: "light" },
  { name: "desktop-dark", width: 1440, height: 900, scheme: "dark" },
  { name: "mobile-light", width: 390, height: 844, scheme: "light" },
  { name: "mobile-dark", width: 390, height: 844, scheme: "dark" },
];

const views = process.env.UI_CHANGED === "1" ? allViews : [allViews[0]];
async function checkSearchFixture(page, view) {
  let failNext = false;
  let lastBody = "";
  await page.route("**/admin-ajax.php", async (route) => {
    lastBody = route.request().postData() || "";
    if (failNext) { failNext = false; return route.abort(); }
    const q = new URLSearchParams(lastBody).get("q") || "";
    const data = q.includes("alp")
      ? [{ title: "Alpha Post", url: "https://example.invalid/alpha" }]
      : [];
    return route.fulfill({
      contentType: "application/json",
      body: JSON.stringify({ success: true, data }),
    });
  });
  await page.goto(pathToFileURL(fixturePath).href, {
    waitUntil: "domcontentloaded",
    timeout: 20000,
  });
  const items = page.locator("[data-search-item]:visible");
  const total = await items.count();
  if (total < 3) throw new Error(`Fixture items missing (${view.name}): ${total}`);
  await page.fill("[data-search-input]", "alp");
  await page.waitForFunction(
    () => document.querySelector("[data-search-item]")?.textContent.includes("Alpha Post"),
    null, { timeout: 5000 },
  );
  if (!lastBody.includes("action=example_search") ||
      !lastBody.includes("_ajax_nonce=fixture-nonce")) {
    throw new Error(`AJAX nonce/action missing (${view.name}): ${lastBody}`);
  }
  failNext = true;
  await page.fill("[data-search-input]", "bet");
  await page.waitForFunction(
    () => document.querySelector("[data-search-item]")?.textContent.trim() === "Beta",
    null, { timeout: 5000 },
  );
  await page.fill("[data-search-input]", "no-such-item-zzz");
  await page.waitForFunction(
    () => document.querySelectorAll("[data-search-item]").length === 0,
    null, { timeout: 5000 },
  );
  const emptyVisible = await page.locator("[data-search-empty]:visible").count();
  if (emptyVisible !== 1) throw new Error(`Empty state missing (${view.name})`);
  await page.fill("[data-search-input]", "");
  if ((await items.count()) !== total) {
    throw new Error(`Filter reset failed (${view.name})`);
  }
}

const { chromium } = await import("playwright");
const browser = await chromium.launch();
mkdirSync("test-results", { recursive: true });
try {
  for (const view of views) {
    const context = await browser.newContext({
      viewport: { width: view.width, height: view.height },
      colorScheme: view.scheme,
    });
    const page = await context.newPage();
    if (targetUrl) {
      const response = await page.goto(targetUrl, {
        waitUntil: "domcontentloaded",
        timeout: 20000,
      });
      if (!response || response.status() >= 400) {
        throw new Error(
          `Staging smoke failed (${view.name}) status ${response?.status()}`,
        );
      }
    } else {
      await checkSearchFixture(page, view);
    }
    await page.screenshot({ path: `test-results/${view.name}.png` });
    await context.close();
    console.log(
      `Playwright ${targetUrl ? "smoke" : "search fixture"} passed: ${view.name}`,
    );
  }
} finally {
  await browser.close();
}
