// Playwright smoke gate: mobile + desktop, light + dark evidence.
// Without STAGING_URL it verifies nothing live and exits 0, saying so.
const targetUrl = process.env.STAGING_URL || "";

if (!targetUrl) {
  console.log("STAGING_URL not set; skipping live Playwright smoke gate.");
  process.exit(0);
}

const { chromium } = await import("playwright");
const browser = await chromium.launch();
const views = [
  { name: "desktop-light", width: 1440, height: 900, scheme: "light" },
  { name: "desktop-dark", width: 1440, height: 900, scheme: "dark" },
  { name: "mobile-light", width: 390, height: 844, scheme: "light" },
  { name: "mobile-dark", width: 390, height: 844, scheme: "dark" },
];

try {
  for (const view of views) {
    const context = await browser.newContext({
      viewport: { width: view.width, height: view.height },
      colorScheme: view.scheme,
    });
    const page = await context.newPage();
    const response = await page.goto(targetUrl, {
      waitUntil: "domcontentloaded",
      timeout: 20000,
    });
    if (!response || response.status() >= 400) {
      throw new Error(
        `Staging smoke failed (${view.name}) status ${response?.status()}`,
      );
    }
    await page.screenshot({ path: `test-results/${view.name}.png` });
    await context.close();
    console.log(`Playwright smoke passed: ${view.name}`);
  }
} finally {
  await browser.close();
}
