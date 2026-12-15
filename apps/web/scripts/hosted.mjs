// Explicit opt-in. Uses only two ordinary pilot users, never the management or admin API.
import { chromium } from "playwright";
import { createHash, randomUUID } from "node:crypto";
import { readFileSync } from "node:fs";
import { parseEnv } from "node:util";

const sha = bytes => createHash("sha256").update(bytes).digest("hex");
const bucket = "inspection-evidence";
let stage = "read local settings";
let browser;
const cleanups = [];

function check(condition) {
  if (!condition) throw new Error("Check failed");
}

async function fixture(page, visit) {
  // Draw two tiny JPEGs from scratch. No phone or field photos are read.
  const data = await page.evaluate(second => {
    const canvas = document.createElement("canvas");
    canvas.width = 240;
    canvas.height = 160;
    const c = canvas.getContext("2d");
    c.fillStyle = "#ded9cc";
    c.fillRect(0, 0, 240, 160);
    c.fillStyle = "#214849";
    c.fillRect(60, 30, 120, 80);
    c.fillText("SYNTHETIC TEST", 78, 18);
    if (second) {
      c.fillStyle = "#e6a137";
      c.fillRect(110, 84, 42, 30);
      c.fillRect(110, 114, 5, 18);
      c.fillRect(147, 114, 5, 18);
    }
    return canvas.toDataURL("image/jpeg", 0.78).split(",")[1];
  }, visit);
  return Buffer.from(data, "base64");
}

async function run() {
  const env = parseEnv(readFileSync(new URL("../.env.local", import.meta.url), "utf8"));
  const base = env.NEXT_PUBLIC_SUPABASE_URL;
  const key = env.NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY;
  const site = env.NEXT_PUBLIC_SITE_URL;
  check(/^https:\/\/[a-z0-9]+\.supabase\.co$/.test(base));
  check(/^sb_publishable_[a-z0-9_-]+$/i.test(key));
  check(/^https:\/\/[a-z0-9-]+\.vercel\.app$/.test(site));
  check(process.argv[2] === "--write-synthetic" && process.argv[3] === site);
  const users = ["OWNER", "OUTSIDER"].map(role => {
    const email = process.env["AP_" + role + "_EMAIL"];
    const password = process.env["AP_" + role + "_PASSWORD"];
    check(email && password);
    delete process.env["AP_" + role + "_PASSWORD"];
    delete process.env["AP_" + role + "_EMAIL"];
    return { email, password };
  });
  check(users[0].email !== users[1].email);
  async function request(path, token, body, allowed = [200, 201, 204], raw = false) {
    const jpeg = Buffer.isBuffer(body);
    const response = await fetch(base + path, {
      method: body === undefined ? "GET" : "POST",
      headers: {
        apikey: key,
        ...(token && { Authorization: "Bearer " + token }),
        ...(body !== undefined && { "Content-Type": jpeg ? "image/jpeg" : "application/json" }),
      },
      body: jpeg ? body : JSON.stringify(body),
      redirect: "error", signal: AbortSignal.timeout(30000),
    });
    if (!allowed.includes(response.status)) {
      console.error("Unexpected HTTP status", response.status);
      throw new Error();
    }
    if (raw) return response;
    const text = await response.text();
    return text ? JSON.parse(text) : null;
  }

  stage = "Supabase password sessions";
  const sessions = [];
  for (const user of users) {
    const session = await request("/auth/v1/token?grant_type=password", null, user);
    check(session.access_token);
    cleanups.push(() => request("/auth/v1/logout?scope=local", session.access_token, {}));
    check(session.user?.id && session.user.email_confirmed_at && session.user.role === "authenticated");
    sessions.push({ id: session.user.id, token: session.access_token });
  }
  const [owner, outsider] = sessions;
  check(owner.id !== outsider.id);
  console.log("PASS: distinct ordinary password sessions");
  stage = "PostgREST private schema exclusion";
  const profile = await fetch(base + "/rest/v1/organizations?select=id&limit=0", {
    headers: { apikey: key, Authorization: "Bearer " + owner.token, "Accept-Profile": "ap_private" },
    redirect: "error", signal: AbortSignal.timeout(30000),
  });
  check(profile.status === 406 && (await profile.json()).code === "PGRST106");
  console.log("PASS: PostgREST rejects the private schema");

  stage = "deployed owner login and workspace creation";
  browser = await chromium.launch({ timeout: 90000 });
  const context = await browser.newContext({ serviceWorkers: "block" });
  const page = await context.newPage();
  page.setDefaultTimeout(30000);
  let pageErrors = 0;
  page.on("pageerror", () => pageErrors++);
  const res = await page.goto(site + "/review", { waitUntil: "networkidle" });
  check(res.ok() && page.url() === site + "/review");
  check(res.headers()["content-security-policy"]?.split(";").some(
    rule => rule.trim() === "connect-src 'self' " + base
  ));
  const button = name => page.getByRole("button", { name, exact: true });
  async function login(index) {
    await page.getByLabel("Email").fill(users[index].email);
    await page.getByLabel("Password").fill(users[index].password);
    await button("Sign in").click();
    await button("Sign out").waitFor();
    await page.getByText(sessions[index].id, { exact: true }).waitFor();
  }
  async function logout() {
    const [result] = await Promise.all([
      page.waitForResponse(r => r.url().startsWith(base + "/auth/v1/logout") && r.request().method() === "POST"),
      button("Sign out").click(),
    ]);
    check(result.ok());
    await page.getByRole("button", { name: "Sign in", disabled: false }).waitFor();
    check(await page.locator(".comparison img, code, .visits").count() === 0);
  }
  await login(0);
  const label = "AccessProof synthetic " + randomUUID().slice(0, 8);
  const picker = page.getByRole("combobox", { name: "Workspace", exact: true });
  await page.getByText("Create a workspace", { exact: true }).click();
  await page.getByLabel("Name", { exact: true }).fill(label);
  const [created] = await Promise.all([
    page.waitForResponse(r => r.url() === base + "/rest/v1/rpc/create_workspace" && r.request().method() === "POST"),
    button("Create workspace").click(),
  ]);
  check(created.ok());
  const org = await created.json();
  check(/^[0-9a-f-]{36}$/.test(org));
  await page.getByText(org, { exact: true }).waitFor();
  check(await picker.inputValue() === org);
  console.log("PASS: production /review created a workspace through create_workspace");

  const pictures = { reference: await fixture(page, false), visit: await fixture(page, true) };
  const id = randomUUID();
  const payload = {
    id, created_by: owner.id, checkpoint_id: randomUUID(), name: "Synthetic test entrance",
    polygon: [[.1,.1],[.9,.1],[.9,.9],[.1,.9]], captured_ms: Date.now(),
    state: "CANDIDATE", model: "synthetic-test-only", config: "synthetic",
    decision: "CORRECT", notes: "Synthetic comparison " + id.slice(0, 8),
    findings: [{ label: "chair", score: .5, hits: 3, box: [.45,.525,.635,.83] }],
  };
  for (const [kind, bytes] of Object.entries(pictures)) {
    check(bytes.length < 20000);
    payload[kind + "_sha256"] = sha(bytes);
    payload[kind + "_bytes"] = bytes.length;
  }
  const rpc = (name, actor, params, allowed) =>
    request("/rest/v1/rpc/" + name, actor.token, { p_org: org, ...params }, allowed);
  const reserve = (actor = owner, submitted = payload, allowed) =>
    rpc("reserve_inspection", actor, { p_payload: submitted }, allowed);
  const finish = (actor = owner, allowed) => rpc("finish_inspection", actor, { p_id: id }, allowed);
  const object = kind => [bucket,org,owner.id,id,kind+".jpg"].join("/");
  const upload = (kind, actor = owner, allowed) =>
    request("/storage/v1/object/" + object(kind), actor.token, pictures[kind], allowed);
  const getFile = (kind, token, allowed) =>
    request("/storage/v1/object/authenticated/" + object(kind), token, undefined, allowed, true);
  const visits = "/rest/v1/inspections?id=eq." + id + "&select=id,completed_at,evidence(kind,bytes,sha256)";
  const view = (actor, filter = "") => request(visits + filter, actor.token);
  const denied = [400, 401, 403, 404];
  const expectDenial = async response => {
    check(!response.ok && !response.headers.get("content-type")?.startsWith("image/"));
    await response.body?.cancel();
  };

  stage = "reserve and interrupt after reference";
  check(await reserve() === id);
  await upload("reference");
  const incomplete = await finish(owner, [400]);
  check(incomplete.code === "P0001" && incomplete.message === "Missing or invalid uploads");
  check((await view(owner))[0].completed_at === null);
  check((await view(owner, "&completed_at=not.is.null")).length === 0);
  console.log("PASS: one uploaded JPEG cannot be finalised or listed as complete");

  stage = "outsider, anonymous and ownership denials";
  const spaces = await request("/rest/v1/organizations?id=eq."+org, outsider.token);
  check(spaces.length === 0 && (await view(outsider)).length === 0);
  for (const created_by of [owner.id, outsider.id]) {
    const refusal = await reserve(outsider, { ...payload, created_by }, [400]);
    check(refusal.code === "P0001" && refusal.message === "Invalid membership or identity");
  }
  check((await finish(outsider, [400])).message === "Not your inspection");
  await upload("visit", outsider, denied);
  await expectDenial(await getFile("reference", outsider.token, denied));
  await expectDenial(await getFile("reference", null, denied));
  const anonymous = await fetch(base + "/storage/v1/object/public/" + object("reference"), {
    redirect: "error", signal: AbortSignal.timeout(30000),
  });
  check(denied.includes(anonymous.status));
  await expectDenial(anonymous);
  console.log("PASS: outsider cannot read, take over or upload. Anonymous and public downloads denied");

  stage = "retry under the original identity";
  check(await reserve() === id);
  // Android attempts both immutable uploads again, then checks the actual stored bytes.
  await upload("reference", owner, [400, 409]);
  await upload("visit");
  async function verifyImages(actor) {
    for (const [kind, bytes] of Object.entries(pictures)) {
      const file = await getFile(kind, actor.token);
      check(file.headers.get("content-type")?.split(";")[0] === "image/jpeg");
      const remote = Buffer.from(await file.arrayBuffer());
      check(remote.length === bytes.length && sha(remote) === sha(bytes));
    }
  }
  await verifyImages(owner);
  check(await finish() === id);
  const completed = (await view(owner))[0].completed_at;
  check(await reserve() === id && await finish() === id);
  const rows = await view(owner);
  check(rows.length === 1 && completed && rows[0].completed_at === completed && rows[0].evidence.length === 2);
  for (const kind of Object.keys(pictures)) {
    const item = rows[0].evidence.find(item => item.kind === kind);
    check(item.bytes === pictures[kind].length && item.sha256 === sha(pictures[kind]));
    await expectDenial(await getFile(kind, outsider.token, denied));
  }
  check((await view(outsider)).length === 0);
  console.log("PASS: retries yielded one completed record and two byte-identical private JPEGs");

  stage = "deployed owner comparison";
  async function compare() {
    await page.getByLabel("Checkpoint and capture time").selectOption(id);
    await page.getByText(payload.notes, { exact: true }).waitFor();
    const images = page.locator(".comparison img");
    check(await images.count() === 2 && await page.locator(".comparison polygon").count() === 2);
    check(await images.evaluateAll(async images => {
      await Promise.all(images.map(i => i.decode()));
      return images.every(i => i.naturalWidth === 240 && i.naturalHeight === 160);
    }));
  }
  await button("Refresh").click();
  await compare();

  stage = "explicit owner grant, member read and immutable identity";
  await page.getByText("Grant member access", { exact: true }).click();
  await page.getByLabel("User ID", { exact: true }).fill(outsider.id);
  await button("Add member").click();
  await page.getByText("Member access granted.").waitFor();
  await logout();
  await verifyImages(outsider);
  check((await reserve(outsider, { ...payload, created_by: outsider.id }, [400])).message === "Inspection conflict");
  check((await finish(outsider, [400])).message === "Not your inspection");
  await login(1);
  await picker.selectOption(org);
  await compare();
  check(await page.getByText("Grant member access", { exact: true }).count() === 0);
  await logout();
  await expectDenial(await getFile("visit", null, denied));
  await expectDenial(await request("/rest/v1/inspections?select=id&id=eq." + id,
    null, undefined, [401, 403], true));
  check(!pageErrors);
  console.log("PASS: both deployed comparisons decoded, member access preserved authorship, sign-out cleared private UI");
}

try {
  await run();
} catch (error) {
  // Never dump request bodies, account details, passwords, token-bearing headers or page state.
  console.error("Hosted smoke failed at", stage, error.name);
  process.exitCode = 1;
} finally {
  await browser?.close();
  const closed = await Promise.allSettled(cleanups.map(f => f()));
  if (closed.some(x => x.status === "rejected")) {
    console.error("Could not confirm all test session logouts.");
    process.exitCode = 1;
  }
}
