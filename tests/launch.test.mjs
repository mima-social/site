// launch.js, the phone download sheet on the home page (#23): the "send me
// updates" tick is double opt-in. It never reaches /api/email-download. The
// browser sends a ticked address to the Loops form the landing page's signup
// uses, so Loops emails a confirmation before anyone joins the list. The rest
// of launch.js is DOM wiring, checked on the real page.
import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";

import sheet from "../launch.js";
import dl from "../download/download.js";

test("the sheet's download email request carries the address and the honeypot, never the updates tick", () => {
  assert.deepEqual(JSON.parse(sheet.emailRequest("someone@example.com", "").body), { email: "someone@example.com", website: "" });
  assert.equal("updates" in JSON.parse(sheet.emailRequest("someone@example.com", "x").body), false);
  assert.equal(sheet.emailRequest("a@b.co", "").method, "POST");
  assert.equal(sheet.emailRequest("a@b.co", "").headers["Content-Type"], "application/json");
});

test("a ticked address goes to the Loops signup form, with the Updates list and the sheet as the source", () => {
  const r = sheet.updatesRequest("some one+tag@example.com");
  assert.equal(r.url, "https://app.loops.so/api/newsletter-form/cmqbfegi407730j0m5jakbstp");
  assert.equal(r.options.method, "POST");
  assert.equal(r.options.headers["Content-Type"], "application/x-www-form-urlencoded");
  assert.equal(r.options.keepalive, true);
  const sent = new URLSearchParams(r.options.body);
  assert.deepEqual([...sent.keys()], ["email", "source", "mailingLists"]);
  assert.equal(sent.get("email"), "some one+tag@example.com");
  assert.equal(sent.get("mailingLists"), "cmqydyxrc4l7d0jy7drbq25ig");
  assert.equal(sent.get("source"), "Mobile download sheet at mima.social 2026.q4");
});

test("the sheet and /download use the same Loops form and list, and differ only in the source", () => {
  const a = sheet.updatesRequest("a@b.co"), b = dl.updatesRequest("a@b.co");
  assert.equal(a.url, b.url);
  const pa = new URLSearchParams(a.options.body), pb = new URLSearchParams(b.options.body);
  assert.equal(pa.get("mailingLists"), pb.get("mailingLists"));
  assert.notEqual(pa.get("source"), pb.get("source"));
});

test("updates are asked for only when the box is ticked, the email went, and no bot filled the honeypot", () => {
  assert.equal(sheet.wantsUpdates({ ticked: true, sent: true, website: "" }), true);
  assert.equal(sheet.wantsUpdates({ ticked: false, sent: true, website: "" }), false);
  assert.equal(sheet.wantsUpdates({ ticked: true, sent: false, website: "" }), false);
  assert.equal(sheet.wantsUpdates({ ticked: true, sent: true, website: "http://spam" }), false);
});

// The wiring: the submit handler builds both requests with the functions
// above, and nothing in the file puts the tick in a request body.
test("launch.js sends the function only emailRequest, and the Loops form only when wantsUpdates says so", async () => {
  const code = (await readFile(new URL("../launch.js", import.meta.url), "utf8")).replace(/\/\/.*$/gm, "");
  assert.match(code, /fetch\("\/api\/email-download", MimaSheet\.emailRequest\(email, website\)\)/);
  assert.match(code, /if \(MimaSheet\.wantsUpdates\(\{ ticked: updates\.checked, sent: true, website: website \}\)\) \{\s*var ask = MimaSheet\.updatesRequest\(email\);\s*fetch\(ask\.url, ask\.options\)/);
  assert.doesNotMatch(code, /updates\s*:\s*updates\.checked/);
  assert.equal(code.match(/fetch\(/g).length, 2);
});

// The two forms say the same thing when the email has gone.
test("the sheet's success copy matches /download's", async () => {
  const home = await readFile(new URL("../index.html", import.meta.url), "utf8");
  const page = await readFile(new URL("../download/index.html", import.meta.url), "utf8");
  for (const line of ["Check your email!", "Your Mima download is waiting for you.", "To get updates, confirm your subscription in the second email."]) {
    assert.ok(home.includes(line), "index.html: " + line);
    assert.ok(page.includes(line), "download/index.html: " + line);
  }
  assert.match(home, /<p class="sent-confirm" hidden>/);
});

// The rotating headline word (#92 review): which words take part depends on
// the heading's width, so it is worked out again whenever the width changes,
// not once at load. A fresh load at 390px was fine; a page loaded at 844px
// and narrowed to 390px kept "missed conversations." and it ran off the
// screen.
test("the rotating words are the ones that fit, without the first word's repeat", () => {
  const all = ["algorithms.", "drama.", "ads.", "missed conversations.", "algorithms."];
  assert.deepEqual(sheet.MimaSwap.fitting(all, () => true), ["algorithms.", "drama.", "ads.", "missed conversations."]);
  assert.deepEqual(sheet.MimaSwap.fitting(all, (w) => w.length < 15), ["algorithms.", "drama.", "ads."]);
  assert.deepEqual(sheet.MimaSwap.fitting(all, (w) => w === "ads."), ["ads."]);
});

test("after a width change the rotation carries on from the word showing, or starts again if it no longer fits", () => {
  const wide = ["algorithms.", "drama.", "ads.", "missed conversations."];
  const narrow = ["algorithms.", "drama.", "ads."];
  assert.equal(sheet.MimaSwap.place(narrow, "ads."), 2);
  assert.equal(sheet.MimaSwap.place(narrow, "missed conversations."), 0);
  assert.equal(sheet.MimaSwap.place(wide, "ads."), 2);
  assert.equal(sheet.MimaSwap.place([], "ads."), 0);
});

test("launch.js fits the words again when the window's width changes, with one rotation timer", async () => {
  const code = (await readFile(new URL("../launch.js", import.meta.url), "utf8")).replace(/\/\/.*$/gm, "");
  assert.match(code, /addEventListener\("resize"/);
  assert.match(code, /MimaSwap\.fitting\(all,/);
  assert.doesNotMatch(code, /setTimeout\(next, 1100\)\s*;\s*\}\);/, "the first rotation must not be started unconditionally");
});
