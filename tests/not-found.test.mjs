// 404.html (#64): its scripts, run with no browser and no network. The page
// must queue exactly one page_not_found event for Google Analytics, and its
// "Did you mean" line may only ever link to a real page.
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import vm from "node:vm";

const html = readFileSync(new URL("../404.html", import.meta.url), "utf8");
const scripts = [...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map((m) => m[1]);
const known = JSON.parse(html.match(/<script type="application\/json" id="known-pages">([\s\S]*?)<\/script>/)[1]);

function load(pathname, referrer = "") {
  // The line reads "Did you mean <a>title</a>?": `shown` is what a reader sees.
  const mark = { hidden: false };
  const hint = {
    hidden: true, href: null, textContent: null,
    get shown() { return "Did you mean " + this.textContent + (mark.hidden ? "" : "?"); },
  };
  const link = { set href(v) { hint.href = v; }, set textContent(v) { hint.textContent = v; } };
  const tip = { querySelector: (s) => ({ a: link, ".lost-mark": mark })[s] || null, set hidden(v) { hint.hidden = v; } };
  const document = {
    referrer,
    getElementById: (id) => (id === "known-pages" ? { textContent: JSON.stringify(known) } : id === "did-you-mean" ? tip : null),
    createElement: () => ({}),
    head: { appendChild() {} },
  };
  const window = { document, location: { pathname }, addEventListener() {}, JSON, Math, Date, decodeURIComponent };
  window.window = window;
  const context = vm.createContext(window);
  for (const s of scripts) vm.runInContext(s, context);
  return { events: Array.from(window.dataLayer, (a) => Array.from(a)), hint };
}

test("there are inline scripts to run, and a list of real pages", () => {
  assert.ok(scripts.length >= 2);
  assert.ok(known.length > 3);
  for (const [url, title] of known) {
    assert.match(url, /^\/(learn|guides)\/[a-z0-9-]+\/$/);
    assert.ok(title.length > 3);
  }
});

test("queues one page_not_found event with the path and the referrer", () => {
  const { events } = load("/learn/old/thing/", "https://example.com/a-post");
  const found = events.filter((e) => e[0] === "event" && e[1] === "page_not_found");
  assert.equal(found.length, 1);
  assert.deepEqual({ ...found[0][2] }, { page_path: "/learn/old/thing/", page_referrer: "https://example.com/a-post" });
});

test("suggests the real page when the last part of the path is nearly its name", () => {
  const [target, title] = known[0];
  const slug = target.split("/")[2];
  const { hint } = load("/" + slug.slice(0, -1) + "/");
  assert.equal(hint.hidden, false);
  assert.equal(hint.href, target);
  assert.equal(hint.textContent, title);
});

test("an exact slug at the wrong address is suggested too", () => {
  const [target] = known[known.length - 1];
  const { hint } = load("/old/" + target.split("/")[2]);
  assert.equal(hint.href, target);
});

test("suggests nothing for an unrelated path, and never echoes the path", () => {
  for (const path of ["/no-such-page-xyz", "/", "/%E0%A4%A", "/<img src=x onerror=alert(1)>/"]) {
    const { hint, events } = load(path);
    assert.equal(hint.hidden, true, path);
    assert.equal(hint.href, null, path);
    assert.equal(events.filter((e) => e[1] === "page_not_found").length, 1, path);
  }
});

test("a title that is a question gets one question mark, not two (#67 review)", () => {
  const question = known.find(([, title]) => title.endsWith("?"));
  const plain = known.find(([, title]) => !title.endsWith("?"));
  assert.ok(question && plain);
  for (const [target, title] of [question, plain]) {
    const { hint } = load("/" + target.split("/")[2].slice(0, -1) + "/");
    assert.equal(hint.href, target);
    assert.equal(hint.shown, "Did you mean " + title.replace(/\?$/, "") + "?");
    assert.doesNotMatch(hint.shown, /\?\?$/);
  }
});
