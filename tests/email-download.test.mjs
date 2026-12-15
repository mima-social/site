// netlify/functions/email-download.mjs (#12, #23): sends the download-link
// email and nothing else. Signing up for updates is the browser's job, through
// the Loops form, so that Loops' double opt-in applies. The function must never
// add anyone to a list, whatever it is sent.
import test, { beforeEach, afterEach } from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";

const { default: handler, config } = await import("../netlify/functions/email-download.mjs");

const URL_ = "https://www.mima.social/api/email-download";
const EMAIL = "someone@example.com";
let calls, logged, realFetch, realError, sendStatus;

beforeEach(() => {
  process.env.LOOPS_API_KEY = "test-key";
  process.env.LOOPS_DOWNLOAD_EMAIL_ID = "tx-1";
  // Still set in Netlify until someone deletes it: the function must not use it.
  process.env.LOOPS_MAILING_LIST_ID = "list-1";
  calls = []; logged = []; sendStatus = 200;
  realFetch = globalThis.fetch; realError = console.error;
  console.error = (...a) => logged.push(a.join(" "));
  globalThis.fetch = async (url, opt = {}) => {
    calls.push({ url: String(url), method: opt.method || "GET", headers: opt.headers || {}, body: opt.body ? JSON.parse(opt.body) : null });
    return new Response(JSON.stringify({ success: sendStatus === 200 }), { status: sendStatus });
  };
});
afterEach(() => { globalThis.fetch = realFetch; console.error = realError; });

const post = (body, headers = {}) => handler(new Request(URL_, {
  method: "POST", headers: { "Content-Type": "application/json", ...headers },
  body: typeof body === "string" ? body : JSON.stringify(body)
}));

test("sends one transactional email with the download page link", async () => {
  const res = await post({ email: EMAIL, website: "" });
  assert.equal(res.status, 200);
  assert.deepEqual(await res.json(), { ok: true });
  assert.equal(calls.length, 1);
  assert.equal(calls[0].url, "https://app.loops.so/api/v1/transactional");
  assert.equal(calls[0].method, "POST");
  assert.equal(calls[0].headers.Authorization, "Bearer test-key");
  assert.deepEqual(calls[0].body, {
    transactionalId: "tx-1",
    email: EMAIL,
    dataVariables: { downloadUrl: "https://www.mima.social/download?from=email" }
  });
});

test("ignores 'updates': no contact is created or updated, and nobody joins a list", async () => {
  for (const updates of [true, "true", 1, "on", { yes: true }]) {
    calls = [];
    const res = await post({ email: EMAIL, updates, website: "" });
    assert.equal(res.status, 200);
    assert.deepEqual(calls.map((c) => c.url), ["https://app.loops.so/api/v1/transactional"], JSON.stringify(updates));
    assert.equal(calls.some((c) => /\/contacts\b/.test(c.url)), false);
    const sent = JSON.stringify(calls[0].body);
    assert.doesNotMatch(sent, /mailingLists|subscribed|optInAt|list-1/);
  }
});

test("the function's code has no contacts call and no mailing list", async () => {
  const code = await readFile(new URL("../netlify/functions/email-download.mjs", import.meta.url), "utf8");
  assert.doesNotMatch(code, /contacts\/(create|update)|LOOPS_MAILING_LIST_ID|mailingLists|body\.updates/);
});

test("a filled honeypot gets 200 and sends nothing", async () => {
  const res = await post({ email: EMAIL, updates: true, website: "http://spam" });
  assert.equal(res.status, 200);
  assert.deepEqual(await res.json(), { ok: true });
  assert.equal(calls.length, 0);
});

test("rejects bad input with 400 and calls nothing", async () => {
  for (const body of ["not json", { email: "nope" }, {}, { email: "a@b.c".padStart(300, "a") }]) {
    assert.equal((await post(body)).status, 400);
  }
  assert.equal(calls.length, 0);
});

test("rejects other methods with 405 and other sites with 403", async () => {
  assert.equal((await handler(new Request(URL_, { method: "GET" }))).status, 405);
  assert.equal((await post({ email: EMAIL }, { Origin: "https://evil.example" })).status, 403);
  assert.equal((await post({ email: EMAIL }, { Origin: "https://www.mima.social" })).status, 200);
  assert.equal(calls.length, 1);
});

test("returns 502 when Loops can't send, and logs why", async () => {
  sendStatus = 500;
  const res = await post({ email: EMAIL, updates: true });
  assert.equal(res.status, 502);
  assert.equal((await res.json()).ok, false);
  assert.equal(calls.length, 1);
  assert.equal(logged.length, 1);
});

test("is rate limited per IP at /api/email-download", () => {
  assert.equal(config.path, "/api/email-download");
  assert.deepEqual(config.rateLimit, { windowLimit: 5, windowSize: 60, aggregateBy: ["ip", "domain"] });
});
