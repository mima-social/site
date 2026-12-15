// download/download.js (#81): which visitors the /download page may start the
// .dmg for. Only a Mac desktop browser, and only once. The rest of the file is
// DOM wiring, checked on the real page.
import test from "node:test";
import assert from "node:assert/strict";

import dl from "../download/download.js";

const UA = {
  macSafari: "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/26.0 Safari/605.1.15",
  macChrome: "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36",
  macFirefox: "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:145.0) Gecko/20100101 Firefox/145.0",
  iphone: "Mozilla/5.0 (iPhone; CPU iPhone OS 26_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/26.0 Mobile/15E148 Safari/604.1",
  ipadMobile: "Mozilla/5.0 (iPad; CPU OS 26_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/26.0 Mobile/15E148 Safari/604.1",
  android: "Mozilla/5.0 (Linux; Android 16; Pixel 10) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Mobile Safari/537.36",
  windows: "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36",
  linux: "Mozilla/5.0 (X11; Linux x86_64; rv:145.0) Gecko/20100101 Firefox/145.0",
  chromeOS: "Mozilla/5.0 (X11; CrOS x86_64 14541.0.0) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36"
};
const os = (userAgent, maxTouchPoints, uaPlatform) => dl.platform({ userAgent, maxTouchPoints, uaPlatform });

test("a Mac desktop browser is a Mac: Safari, Chrome and Firefox", () => {
  assert.equal(os(UA.macSafari, 0), "mac");
  assert.equal(os(UA.macChrome, 0, "macOS"), "mac");
  assert.equal(os(UA.macFirefox, 0), "mac");
  // Old browsers have no maxTouchPoints at all.
  assert.equal(os(UA.macSafari, undefined), "mac");
});

test("an iPad asking for the desktop site says Macintosh, and its touch points give it away", () => {
  assert.equal(os(UA.macSafari, 5), "ios");
  // Chrome's device toolbar: a Mac that reports touch is still not downloaded to.
  assert.equal(os(UA.macChrome, 5, "macOS"), "ios");
});

test("phones and tablets are never a Mac", () => {
  assert.equal(os(UA.iphone, 5), "ios");
  assert.equal(os(UA.ipadMobile, 5), "ios");
  assert.equal(os(UA.android, 5, "Android"), "android");
  // A phone address wins even when the browser underneath is a Mac's (an overridden address).
  assert.equal(os(UA.iphone, 0, "macOS"), "ios");
  assert.equal(os(UA.android, 0, "macOS"), "android");
});

test("Windows, Linux and everything else are named, and are not a Mac", () => {
  assert.equal(os(UA.windows, 0, "Windows"), "windows");
  assert.equal(os(UA.windows, 10), "windows");
  assert.equal(os(UA.linux, 0), "linux");
  assert.equal(os(UA.chromeOS, 0, "Chrome OS"), "other");
  assert.equal(os(UA.chromeOS, 0), "other");
  assert.equal(os("", 0), "other");
  assert.equal(os(undefined, undefined), "other");
});

test("the browser's own platform answer beats a Macintosh address", () => {
  assert.equal(os(UA.macChrome, 0, "Windows"), "windows");
  assert.equal(os(UA.macChrome, 0, "Linux"), "linux");
  assert.equal(os(UA.windows, 0, "macOS"), "mac");
});

const base = { os: "mac", nodl: false, started: false, prerendering: false, visible: true };
const plan = (over) => dl.plan({ ...base, ...over });

test("a Mac that is looking at the page gets the download", () => {
  assert.equal(plan({}), "start");
});

test("no other platform is ever sent the file, whatever else is true", () => {
  for (const name of ["ios", "android", "windows", "linux", "other", undefined, ""]) {
    assert.equal(plan({ os: name }), "unsupported", String(name));
    assert.equal(plan({ os: name, started: true, nodl: true }), "unsupported", String(name));
  }
});

test("?nodl=1 shows the page without downloading", () => {
  assert.equal(plan({ nodl: true }), "off");
  assert.equal(plan({ nodl: true, started: true }), "off");
});

test("a reload does not start a second download", () => {
  assert.equal(plan({ started: true }), "already");
  assert.equal(plan({ started: true, visible: false }), "already");
});

test("a prerendered or background page waits until someone looks at it", () => {
  assert.equal(plan({ prerendering: true }), "wait");
  assert.equal(plan({ visible: false }), "wait");
});

test("the placement comes from ?from=, and only a plain word is kept", () => {
  assert.equal(dl.placement("?from=hero"), "hero");
  assert.equal(dl.placement("?utm_source=x&from=learn_bar"), "learn_bar");
  assert.equal(dl.placement(""), "direct");
  assert.equal(dl.placement("?from="), "direct");
  assert.equal(dl.placement("?from=%3Cscript%3E"), "direct");
  assert.equal(dl.placement("?from=" + "a".repeat(80)), "direct");
});

// Double opt-in (#23): the updates tick never reaches /api/email-download.
// The browser sends the address to the Loops form the landing page's signup
// uses, so Loops emails a confirmation before anyone joins the list.
test("the download email request carries the address and the honeypot, never the updates tick", () => {
  assert.deepEqual(JSON.parse(dl.emailRequest("someone@example.com", "").body), { email: "someone@example.com", website: "" });
  assert.equal("updates" in JSON.parse(dl.emailRequest("someone@example.com", "x").body), false);
  assert.equal(dl.emailRequest("a@b.co", "").headers["Content-Type"], "application/json");
});

test("a ticked address goes to the Loops signup form, with the Updates list and this page as the source", () => {
  const r = dl.updatesRequest("some one+tag@example.com");
  assert.equal(r.url, "https://app.loops.so/api/newsletter-form/cmqbfegi407730j0m5jakbstp");
  assert.equal(r.options.method, "POST");
  assert.equal(r.options.headers["Content-Type"], "application/x-www-form-urlencoded");
  assert.equal(r.options.keepalive, true);
  const sent = new URLSearchParams(r.options.body);
  assert.deepEqual([...sent.keys()], ["email", "source", "mailingLists"]);
  assert.equal(sent.get("email"), "some one+tag@example.com");
  assert.equal(sent.get("mailingLists"), "cmqydyxrc4l7d0jy7drbq25ig");
  assert.equal(sent.get("source"), "Download page at mima.social 2026.q4");
});

test("updates are asked for only when the box is ticked, the email went, and no bot filled the honeypot", () => {
  assert.equal(dl.wantsUpdates({ ticked: true, sent: true, website: "" }), true);
  assert.equal(dl.wantsUpdates({ ticked: false, sent: true, website: "" }), false);
  assert.equal(dl.wantsUpdates({ ticked: true, sent: false, website: "" }), false);
  assert.equal(dl.wantsUpdates({ ticked: true, sent: true, website: "http://spam" }), false);
});

// The owner's bug on PR #83: the download was started with location.assign(),
// which navigates the tab. When the file's host is down or blocked, the browser
// replaced the thanks page with its own error page. The file now loads in a
// hidden frame, so whatever happens to it, the page stays.
function fakeDocument() {
  const made = [];
  const doc = {
    made,
    body: { children: [], appendChild(el) { this.children.push(el); return el; } },
    createElement(tag) { const el = { tag, attrs: {}, style: {}, setAttribute(k, v) { this.attrs[k] = v; } }; made.push(el); return el; }
  };
  return doc;
}

test("the file is started in a hidden frame, once, and the tab is never navigated", () => {
  const doc = fakeDocument();
  const frame = dl.startDownload(doc, "/download/mima.dmg");
  assert.equal(doc.made.length, 1);
  assert.equal(frame.tag, "iframe");
  assert.equal(frame.src, "/download/mima.dmg");
  assert.deepEqual(doc.body.children, [frame]);
  // Out of sight, and out of the way of keyboards and screen readers.
  assert.equal(frame.style.display, "none");
  assert.equal(frame.attrs["aria-hidden"], "true");
  assert.equal(frame.tabIndex, -1);
});

test("download.js never sends the tab itself to the file", async () => {
  const { readFile } = await import("node:fs/promises");
  const code = (await readFile(new URL("../download/download.js", import.meta.url), "utf8")).replace(/\/\/.*$/gm, "");
  assert.doesNotMatch(code, /location\s*\.\s*(assign|replace)\s*\(/);
  assert.doesNotMatch(code, /location(\s*\.\s*href)?\s*=[^=]/);
  assert.doesNotMatch(code, /window\s*\.\s*open\s*\(/);
});

// Owner, 2026-12-14: the page can't know whether a background download
// succeeded, so the chip says what the page did, never that the file arrived.
test("the chip says the download is starting, and never claims it started or finished", () => {
  assert.equal(dl.chipText("start"), "Your download is starting…");
  assert.equal(dl.chipText("already"), "Your download was started earlier");
  for (const state of ["off", "wait", "unsupported", undefined]) assert.equal(dl.chipText(state), "");
  for (const state of ["start", "already"]) {
    assert.doesNotMatch(dl.chipText(state), /^Download (already )?started$|downloaded|complete|finished|done/i);
  }
});
