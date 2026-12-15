// Synthetic browser test using intercepted HTTP. No live account or backend.
// This verifies the client only. Database and storage authorization require
// the separate Supabase tests and a real deployment smoke test.
import assert from "node:assert/strict";
import { createHash } from "node:crypto";

const project = "https://synthetic-test.supabase.co";
const actor = "674583db-9509-435a-8125-a1fa5c17c860";
const org = "72b1719e-e0e8-4368-a81a-e79635bb0409";
const visit = "59c7289b-04e8-4634-bf48-79478abb8c2d";

export async function testReview(page) {
  const bytes = Buffer.from(await page.evaluate(() => {
    const canvas = document.createElement("canvas");
    return canvas.toDataURL("image/jpeg").split(",")[1];
  }), "base64");
  const digest = createHash("sha256").update(bytes).digest("hex");
  const user = { id: actor, email: "reviewer@example.invalid", role: "authenticated" };
  const expiry = Math.floor(Date.now()/1000) + 3600;
  const claims = Buffer.from(JSON.stringify({ sub: actor, exp: expiry })).toString("base64url");
  const session = {
    access_token: "e30." + claims + ".c2ln", refresh_token: "synthetic",
    expires_in: 3600, expires_at: expiry, token_type: "bearer", user,
  };
  const calls = [];
  let corrupt = false;
  await page.route(project + "/**", async route => {
    const url = new URL(route.request().url());
    const path = url.pathname;
    calls.push(path);
    if (path === "/auth/v1/token") return route.fulfill({ json: session });
    assert.equal(route.request().headers().authorization, "Bearer " + session.access_token);
    if (path === "/auth/v1/logout") {
      assert.equal(url.searchParams.get("scope"), "local");
      return route.fulfill({ status: 204 });
    }
    if (path === "/rest/v1/organizations") {
      return route.fulfill({ json: [{ name: "Synthetic workspace", id: org, created_by: actor }] });
    }
    if (path === "/rest/v1/inspections") {
      assert.equal(url.searchParams.get("completed_at"), "not.is.null");
      assert.equal(url.searchParams.get("org_id"), "eq." + org);
      return route.fulfill({ json: [{
        id: visit, org_id: org, created_by: actor, captured_ms: 1000000, model: "synthetic",
        state: "CANDIDATE", checkpoints: { name: "Ramp", polygon: [[0,0],[1,1],[0,1]] },
        decisions: { outcome: "CORRECT", notes: "Synthetic note" },
        findings: [{ detail: { label: "chair", hits: 3, score: .84 } }],
        evidence: ["reference","visit"].map(kind => ({
          kind, bytes: bytes.length, sha256: digest, path: [org, actor, visit, kind+".jpg"].join("/"),
        })),
      }] });
    }
    if (/^\/storage\/v1\/object\/(authenticated\/)?inspection-evidence\//.test(path)) {
      const body = Buffer.from(bytes);
      if (corrupt && path.endsWith("visit.jpg")) body[28] ^= 1;
      return route.fulfill({ body, contentType: "image/jpeg" });
    }
    return route.abort();
  });
  await page.getByLabel("Email").fill(user.email);
  await page.getByLabel("Password").fill("synthetic");
  await page.getByRole("button", { name: "Sign in" }).click();
  await page.getByText(org, { exact: true }).waitFor();
  const picker = page.getByLabel("Checkpoint and capture time");
  await picker.selectOption(visit);
  await page.getByText("Synthetic note").waitFor();
  assert.equal(await page.locator(".comparison img").count(), 2);
  assert.equal(await page.locator(".comparison polygon").count(), 2);
  await page.getByRole("checkbox").uncheck();
  assert.equal(await page.locator(".comparison polygon").count(), 0);
  await picker.selectOption("");
  corrupt = true;
  await picker.selectOption(visit);
  await page.getByRole("alert").filter({ hasText: /verification failed/ }).waitFor();
  assert.equal(await page.locator(".comparison img").count(), 0);
  await page.getByRole("button", { name: "Sign out" }).click();
  await page.getByRole("button", { name: "Sign in", disabled: false }).waitFor();
  assert.ok(calls.includes("/auth/v1/logout"));
  assert.equal(await page.locator("code").count(), 0);
  console.log("Mocked review passed, including rejection of modified JPEG bytes and local sign-out.");
}
