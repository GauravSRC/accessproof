// Use the production server so CSP, generated assets and downloads are exercised.
import assert from "node:assert/strict";
import { spawn } from "node:child_process";
import { readFile } from "node:fs/promises";
import { setTimeout as sleep } from "node:timers/promises";
import { chromium } from "playwright";
import { AxeBuilder } from "@axe-core/playwright";

const port = "32417";
const base = process.env.TEST_BASE_URL || "http://127.0.0.1:" + port;
const server = process.env.TEST_BASE_URL ? null : spawn(process.execPath, [
  "node_modules/next/dist/bin/next", "start", "--hostname", "127.0.0.1", "--port", port,
], { stdio: "inherit", windowsHide: true });

async function ready() {
  for (let i = 0; i < 120; i++) {
    if (server && server.exitCode !== null) throw new Error("Next server exited");
    try {
      const response = await fetch(base, { signal: AbortSignal.timeout(6000) });
      if (response.ok) return;
    } catch { /* starting up */ }
    await sleep(500);
  }
  throw new Error("Production page unavailable");
}

let browser;
try {
  await ready();
  browser = await chromium.launch({ timeout: 90000 });
  const context = await browser.newContext({ reducedMotion: "reduce" });
  context.setDefaultTimeout(90000);
  const page = await context.newPage();
  const errors = [];
  page.on("console", event => {
    if (event.type() === "error") errors.push(event.text());
  });
  page.on("pageerror", error => errors.push(error.message));
  page.on("response", response => {
    if (response.status() >= 400) errors.push(response.url() + " " + response.status());
  });
  const response = await page.goto(base, { waitUntil: "networkidle" });
  assert.equal(response.status(), 200);
  assert.match(response.headers()["content-security-policy"], /'nonce-/);
  assert.equal(await page.locator("h1").count(), 1);
  const links = await page.locator("a").evaluateAll(anchors => anchors.map(a => a.getAttribute("href")));
  for (const link of new Set(links)) {
    if (link.startsWith("#")) assert.equal(await page.locator(link).count(), 1, link);
    else if (link.startsWith("/downloads/")) {
      const file = await context.request.get(new URL(link, base).href);
      assert.equal(file.status(), 200);
      const source = await readFile(new URL("../../../docs/" + link.split("/").pop(), import.meta.url));
      assert.ok((await file.body()).equals(source), "Different proposal at " + link);
    } else assert.ok(link === "/" || link === "/review" || link.startsWith("https://"), link);
  }
  assert.equal(await page.locator("a[download]").count(), 2);
  for (const extension of ["pdf", "docx"]) {
    const [download] = await Promise.all([
      page.waitForEvent("download"),
      page.locator('a[download][href$=".' + extension + '"]').click(),
    ]);
    assert.equal(await download.failure(), null);
    assert.equal(download.suggestedFilename(), "AccessProof_Proposal." + extension);
  }

  for (const width of [1440, 1024, 868, 768, 390, 320]) {
    await page.setViewportSize({ width, height: 910 });
    await page.evaluate(() => document.fonts.ready);
    for (const [label, message] of [
      ["Reference", "No supported object detected"],
      ["Low light", "Insufficient evidence"],
      ["Chair", "Potential obstruction candidate"],
    ]) {
      const button = page.getByRole("button", { name: label });
      await button.focus();
      await page.keyboard.press("Enter");
      await page.getByRole("status").getByText(message).waitFor({ timeout: 10000 });
      assert.equal(await button.getAttribute("aria-pressed"), "true");
      assert.equal(await page.locator("button[aria-pressed=true]").count(), 1);
      assert.ok((await page.getByRole("img", { name: /Illustrated library/ }).boundingBox()).height > 150);
      assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth), "Overflow at " + width);
    }
    if ([1440, 390].includes(width)) {
      // Axe injects its own styles. Run on a separate page to keep the application's CSP check independent.
      const auditPage = await context.newPage();
      await auditPage.setViewportSize({ width, height: 910 });
      await auditPage.goto(base, { waitUntil: "networkidle" });
      const { violations } = await new AxeBuilder({ page: auditPage })
        .withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"]).analyze();
      assert.deepEqual(violations.map(v => [v.id, v.nodes.map(n => n.target)]), []);
      await auditPage.close();
    }
    if (process.env.SAVE_SCREENSHOTS) {
      await page.keyboard.press("Home");
      await page.screenshot({ path: "test-results/home-" + width + ".png", fullPage: true });
    }
    console.log("Checked walkthrough and layout at", width);
  }

  const review = await page.goto(new URL("/review", base).href, { waitUntil: "networkidle" });
  assert.equal(review.status(), 200);
  if (links.includes("/review")) {
    await page.getByRole("button", { name: "Sign in" }).waitFor();
    if (process.env.TEST_MOCK_REVIEW === "1") {
      assert.ok(server && review.headers()["content-security-policy"].includes("https://synthetic-test.supabase.co"));
      await (await import("./review.mjs")).testReview(page);
    }
  } else {
    assert.notEqual(process.env.TEST_MOCK_REVIEW, "1");
    await page.getByText(/Team review is not configured/).waitFor();
  }
  assert.deepEqual(errors, []);
  console.log("Public checks passed with two matching proposal files.");
} finally {
  await browser?.close();
  server?.kill();
}
