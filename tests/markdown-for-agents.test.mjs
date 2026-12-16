// netlify/lib/markdown-for-agents.mjs (#62): Markdown for agents that send
// `Accept: text/markdown`. The edge function (netlify/edge-functions/markdown.ts)
// is thin glue around this module, so everything here runs in Node.
import test from "node:test";
import assert from "node:assert/strict";

const { wantsMarkdown, isContentPage, twinFor, estimateTokens, createHandler } =
  await import("../netlify/lib/markdown-for-agents.mjs");

const ORIGIN = "https://www.mima.social";

// ---------- Accept parsing ----------

test("Accept: text/markdown asks for Markdown, in any position", () => {
  assert.equal(wantsMarkdown("text/markdown"), true);
  assert.equal(wantsMarkdown("text/html, text/markdown"), true);
  assert.equal(wantsMarkdown("text/markdown, text/html;q=0.9, */*;q=0.1"), true);
  assert.equal(wantsMarkdown("text/html;q=0.9,text/markdown;q=0.5"), true);
});

test("Accept parsing ignores case, spaces and extra parameters", () => {
  assert.equal(wantsMarkdown("Text/Markdown"), true);
  assert.equal(wantsMarkdown("  text/markdown ; charset=utf-8 ; q=0.8 "), true);
  assert.equal(wantsMarkdown("text/markdown;variant=GFM"), true);
});

test("q=0 means the client refuses Markdown", () => {
  assert.equal(wantsMarkdown("text/markdown;q=0"), false);
  assert.equal(wantsMarkdown("text/markdown; q=0.0, text/html"), false);
  assert.equal(wantsMarkdown("text/markdown;q=0.001"), true);
});

test("browsers, curl and wildcards never get Markdown", () => {
  assert.equal(wantsMarkdown(null), false);
  assert.equal(wantsMarkdown(undefined), false);
  assert.equal(wantsMarkdown(""), false);
  assert.equal(wantsMarkdown("*/*"), false); // curl's default
  assert.equal(wantsMarkdown("text/*"), false);
  assert.equal(wantsMarkdown("text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"), false);
  assert.equal(wantsMarkdown("text/x-markdown"), false);
  assert.equal(wantsMarkdown("text/markdownish"), false);
  assert.equal(wantsMarkdown("text/markdown;q=banana"), false);
});

// ---------- Path to twin: each row of the issue's table ----------

test("Learn pages map to their Markdown twins", () => {
  assert.equal(twinFor("/learn/"), "/learn/index.md");
  assert.equal(twinFor("/learn/mcp-server-bluesky-x-linkedin-mastodon/"), "/learn/mcp-server-bluesky-x-linkedin-mastodon.md");
  assert.equal(twinFor("/learn/topics/ai-agents/"), "/learn/topics/ai-agents.md");
});

test("Guides pages map to their Markdown twins", () => {
  assert.equal(twinFor("/guides/"), "/guides/index.md");
  assert.equal(twinFor("/guides/install-and-connect/"), "/guides/install-and-connect.md");
});

test("Labs posts and drafts map to their twins (#47); the Labs index has none", () => {
  assert.equal(twinFor("/labs/how-a-labs-post-is-built/"), "/labs/how-a-labs-post-is-built.md");
  assert.equal(twinFor("/labs/drafts/compact-sleeve-test/"), "/labs/drafts/compact-sleeve-test.md");
  assert.equal(twinFor("/labs/"), null);
  assert.equal(isContentPage("/labs/"), true); // still a page: Turndown converts it
});

test("a path without its trailing slash maps to the same twin", () => {
  assert.equal(twinFor("/learn"), "/learn/index.md");
  assert.equal(twinFor("/guides"), "/guides/index.md");
  assert.equal(twinFor("/learn/private-unified-social-inbox-mac"), "/learn/private-unified-social-inbox-mac.md");
  assert.equal(twinFor("/learn/topics/reading"), "/learn/topics/reading.md");
});

test("the landing page has no twin but is a content page", () => {
  assert.equal(twinFor("/"), null);
  assert.equal(isContentPage("/"), true);
});

test("a .md path and an asset path have no twin and are not content pages", () => {
  for (const p of ["/learn/index.md", "/learn/topics/reading.md", "/guides/install-and-connect.md",
    "/learn/learn.css", "/learn/learn.js", "/launch.css", "/favicon.svg"]) {
    assert.equal(twinFor(p), null, p);
    assert.equal(isContentPage(p), false, p);
  }
});

// ---------- The skip list: the issue's "Paths to leave out" ----------

const SKIPPED = [
  "/api/email-download", "/api/email-unsubscribe", "/download",
  "/oauth/bluesky/client-metadata.json", "/oauth/",
  "/site-assets/app/board.webp", "/site-assets/", "/assets/logo.svg",
  "/learn/learn.css", "/learn/learn.js", "/launch.css", "/launch.js", "/app.js",
  "/favicon.svg",
  "/app-shots/", "/app-shots", "/app-shots/board.html", "/app-shots/board", "/app-shots/README.md",
  "/learn-src/build.py", "/learn-src/", "/guides-src/guides/install-and-connect.md",
  "/content/partials/connect-agent-howto.md", "/tools/guides_drift.py", "/tests/test_build.py",
  "/netlify/functions/email-download.mjs", "/netlify/edge-functions/markdown.ts",
  "/netlify/lib/markdown-for-agents.mjs", "/netlify.toml", "/_headers", "/_redirects", "/404.html",
  "/README.md", "/DESIGN.md", "/PRODUCT.md",
  "/learn/index.md", "/guides/index.md", "/llms.txt", "/robots.txt", "/sitemap.xml",
  "/2cc6a4774d121117fdfe713396e952cb.txt",
  "/index.html", "/learn/index.html", "/learn/private-unified-social-inbox-mac/index.html",
];

test("skip list: none of the left-out paths is a content page or has a twin", () => {
  for (const p of SKIPPED) {
    assert.equal(isContentPage(p), false, p);
    assert.equal(twinFor(p), null, p);
  }
});

test("odd paths are not content pages", () => {
  for (const p of ["/learn/../app-shots/board/", "/learn//x/", "/learn/a/b/c/", "/learn/UPPER/",
    "/learn/a.b/", "/learn/%2e%2e/", "/learning/", "/guidesx/", "//", "", "/learn/a b/"]) {
    assert.equal(isContentPage(p), false, JSON.stringify(p));
    assert.equal(twinFor(p), null, JSON.stringify(p));
  }
});

test("token estimate is a quarter of the length, rounded up", () => {
  assert.equal(estimateTokens(""), 0);
  assert.equal(estimateTokens("abcd"), 1);
  assert.equal(estimateTokens("abcde"), 2);
});

// ---------- The handler, with fetch, next and convert stubbed ----------

const HTML = "<!doctype html><html><body><main><h1>Hi</h1></main></body></html>";
const htmlResponse = (status = 200, extra = {}) =>
  new Response(HTML, { status, headers: { "Content-Type": "text/html; charset=UTF-8", ETag: '"abc"', ...extra } });

function setup({ twins = {}, page = () => htmlResponse(), convert = async () => "# Hi\n" } = {}) {
  const log = { fetched: [], next: 0, converted: 0, errors: [] };
  const handler = createHandler({
    fetch: async (url, init = {}) => {
      log.fetched.push({ url: String(url), accept: new Headers(init.headers).get("accept") });
      const path = new URL(url).pathname;
      if (path in twins) return typeof twins[path] === "function" ? twins[path]() : twins[path];
      if (path.endsWith(".md")) return new Response("<html>Not found</html>", { status: 404, headers: { "Content-Type": "text/html" } });
      return page();
    },
    convert: async (...a) => { log.converted++; return convert(...a); },
    logError: (...a) => log.errors.push(a.join(" ")),
  });
  const call = (path, { accept, method = "GET" } = {}) =>
    handler(new Request(ORIGIN + path, { method, headers: accept ? { Accept: accept } : {} }),
      { next: async () => { log.next++; return page(); } });
  return { call, log };
}
const md = (body) => new Response(body, { headers: { "Content-Type": "text/markdown; charset=utf-8", "X-Robots-Tag": "noindex" } });

function assertMarkdownHeaders(res, body) {
  assert.equal(res.status, 200);
  assert.equal(res.headers.get("content-type"), "text/markdown; charset=utf-8");
  assert.equal(res.headers.get("x-markdown-tokens"), String(Math.ceil(body.length / 4)));
  assert.equal(res.headers.get("content-signal"), "ai-train=yes, search=yes, ai-input=yes");
  assert.equal(res.headers.get("vary"), "Accept");
  assert.equal(res.headers.get("x-robots-tag"), "noindex");
  assert.equal(res.headers.get("etag"), null); // never the HTML page's validator
}

test("a browser request is not handled at all: Netlify serves it as it always did", async () => {
  const { call, log } = setup();
  for (const accept of ["text/html,application/xhtml+xml,*/*;q=0.8", "*/*", undefined, "text/markdown;q=0"]) {
    assert.equal(await call("/learn/private-unified-social-inbox-mac/", { accept }), undefined, String(accept));
    assert.equal(await call("/", { accept }), undefined, String(accept));
  }
  assert.deepEqual([log.next, log.fetched.length, log.converted], [0, 0, 0]);
});

test("an agent's response that stays HTML keeps an existing Vary and does not repeat Accept", async () => {
  const notHtml = (vary) => () => new Response("{}", { headers: { "Content-Type": "application/json", Vary: vary } });
  let s = setup({ page: notHtml("Accept-Encoding") });
  assert.equal((await s.call("/", { accept: "text/markdown" })).headers.get("vary"), "Accept-Encoding, Accept");
  s = setup({ page: notHtml("accept, Accept-Encoding") });
  assert.equal((await s.call("/", { accept: "text/markdown" })).headers.get("vary"), "accept, Accept-Encoding");
});

// The HTML pages get `Vary: Accept` from _headers, so every path the edge
// function runs on needs a rule there.
test("_headers sends Vary: Accept on every path netlify.toml gives the edge function", async () => {
  const { readFile } = await import("node:fs/promises");
  const root = new URL("../", import.meta.url);
  const toml = await readFile(new URL("netlify.toml", root), "utf8");
  const headers = await readFile(new URL("_headers", root), "utf8");
  const paths = [...toml.matchAll(/^\s*path\s*=\s*"([^"]+)"/gm)].map((m) => m[1]);
  assert.deepEqual(paths, ["/", "/learn/*", "/guides/*"]);
  // Every entry runs only for a request whose Accept mentions text/markdown,
  // in any case (media types are case-insensitive, RFC 9110 8.3.1). Netlify
  // does not document regex flags, so the pattern spells out both cases of
  // each letter with character classes, which every regex engine reads alike.
  const entries = toml.split("[[edge_functions]]").slice(1);
  assert.equal(entries.length, paths.length);
  for (const entry of entries) {
    const m = entry.match(/^\s*\[edge_functions\.header\]\s*\n\s*accept\s*=\s*"([^"]+)"\s*$/m);
    assert.ok(m, "an entry has no Accept header condition");
    assert.doesNotMatch(m[1], /\(\?i\)|\\/, "flags and escapes are not portable across regex engines");
    const gate = new RegExp(m[1]);
    for (const accept of ["text/markdown", "Text/Markdown", "TEXT/MARKDOWN", "text/html;q=0.5, text/Markdown"]) {
      assert.ok(gate.test(accept), `the gate leaves out ${accept}`);
    }
    for (const accept of ["text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8", "*/*", "text/plain"]) {
      assert.ok(!gate.test(accept), `the gate lets in ${accept}`);
    }
  }
  assert.doesNotMatch(toml, /^\s*\[build/m); // no [build] section: the UI's publish settings stay
  for (const path of paths) {
    const rule = headers.split(/\n(?=\S)/).filter((block) => block.split("\n")[0].trim() === path);
    assert.ok(rule.some((block) => /^\s+Vary:\s*Accept\s*$/m.test(block)), `_headers has no "Vary: Accept" for ${path}`);
  }
});

test("a path that is not a content page is not handled at all, even for an agent", async () => {
  const { call, log } = setup();
  for (const p of ["/app-shots/board.html", "/README.md", "/learn/learn.css", "/learn/index.md", "/oauth/bluesky/client-metadata.json"]) {
    assert.equal(await call(p, { accept: "text/markdown" }), undefined, p);
  }
  assert.deepEqual([log.next, log.fetched.length, log.converted], [0, 0, 0]);
});

test("POST is not handled", async () => {
  const { call, log } = setup();
  assert.equal(await call("/", { accept: "text/markdown", method: "POST" }), undefined);
  assert.equal(log.next, 0);
});

test("an agent gets the twin's own content, without Turndown", async () => {
  const twin = "---\ntitle: Inbox\n---\n\n# Inbox\n";
  const { call, log } = setup({ twins: { "/learn/private-unified-social-inbox-mac.md": md(twin) } });
  const res = await call("/learn/private-unified-social-inbox-mac/", { accept: "text/markdown" });
  assert.equal(await res.text(), twin);
  assertMarkdownHeaders(res, twin);
  assert.equal(res.headers.get("x-markdown-source"), "twin");
  assert.deepEqual(log.fetched.map((f) => f.url), [ORIGIN + "/learn/private-unified-social-inbox-mac.md"]);
  assert.deepEqual([log.next, log.converted], [0, 0]);
});

test("the twin fetch does not forward the agent's Accept header", async () => {
  const { call, log } = setup({ twins: { "/learn/index.md": md("# Learn\n") } });
  await call("/learn/", { accept: "text/markdown" });
  assert.doesNotMatch(log.fetched[0].accept || "", /markdown/);
});

test("a twin that 404s falls back to converting the HTML page (Guides or Labs before they merge)", async () => {
  const { call, log } = setup({ convert: async (html, base) => `# Hi from ${base}\n` });
  const res = await call("/labs/how-a-labs-post-is-built/", { accept: "text/markdown" });
  const body = await res.text();
  assert.equal(body, `# Hi from ${ORIGIN}/labs/how-a-labs-post-is-built/\n`);
  assertMarkdownHeaders(res, body);
  assert.equal(res.headers.get("x-markdown-source"), "html");
  assert.deepEqual(log.fetched.map((f) => f.url), [ORIGIN + "/labs/how-a-labs-post-is-built.md"]);
  assert.deepEqual([log.next, log.converted], [1, 1]);
});

// Only a missing twin (404) is converted. Any other failure of the twin
// fetch serves the original HTML page unchanged, with the reason logged: a
// converted page would hide the failure behind a 200 Markdown answer, and a
// body that is not Markdown must never be served as Markdown.
const twinFailures = {
  "a 503": () => new Response("Service Unavailable", { status: 503, headers: { "Content-Type": "text/plain" } }),
  "a 500": () => new Response("oops", { status: 500, headers: { "Content-Type": "text/markdown" } }),
  "a 403": () => new Response("no", { status: 403, headers: { "Content-Type": "text/markdown" } }),
  "a thrown fetch": () => { throw new Error("network down"); },
  "a 200 HTML error page": () => htmlResponse(),
  "a 200 JSON body": () => new Response('{"error":"x"}', { headers: { "Content-Type": "application/json" } }),
  "a 200 with no Content-Type": () => new Response("# Learn\n", { headers: { "Content-Type": "" } }),
  "an empty 200 Markdown body": () => md("  \n"),
};
for (const [name, twin] of Object.entries(twinFailures)) {
  test(`a twin fetch that fails with ${name} serves the original HTML unchanged and logs it`, async () => {
    const { call, log } = setup({ twins: { "/learn/index.md": twin } });
    const res = await call("/learn/", { accept: "text/markdown" });
    assert.equal(res.status, 200);
    assert.equal(res.headers.get("content-type"), "text/html; charset=UTF-8");
    assert.equal(res.headers.get("vary"), "Accept");
    assert.equal(res.headers.get("x-markdown-source"), null);
    assert.equal(await res.text(), HTML);
    assert.deepEqual([log.next, log.converted], [1, 0]);
    assert.match(log.errors.join("\n"), /\/learn\/index\.md/);
  });
}

test("a failed twin on HEAD serves the original page's headers, not Markdown", async () => {
  const { call, log } = setup({ twins: { "/learn/index.md": twinFailures["a 503"] } });
  const res = await call("/learn/", { accept: "text/markdown", method: "HEAD" });
  assert.equal(res.headers.get("content-type"), "text/html; charset=UTF-8");
  assert.deepEqual([log.next, log.converted], [1, 0]);
});

test("a twin with a Markdown Content-Type in any case is served", async () => {
  const twin = "# Learn\n";
  const { call } = setup({ twins: { "/learn/index.md": new Response(twin, { headers: { "Content-Type": "Text/Markdown;charset=UTF-8" } }) } });
  const res = await call("/learn/", { accept: "text/markdown" });
  assert.equal(await res.text(), twin);
  assert.equal(res.headers.get("x-markdown-source"), "twin");
});

test("the landing page is converted from its HTML", async () => {
  const { call, log } = setup();
  const res = await call("/", { accept: "text/html;q=0.5, text/markdown" });
  const body = await res.text();
  assert.equal(body, "# Hi\n");
  assertMarkdownHeaders(res, body);
  assert.deepEqual([log.next, log.fetched.length, log.converted], [1, 0, 1]);
});

test("a page that is missing, redirected or not HTML is returned unchanged, with Vary", async () => {
  for (const page of [
    () => htmlResponse(404),
    () => new Response(null, { status: 301, headers: { Location: "/learn/", "Content-Type": "text/html" } }),
    () => new Response("{}", { status: 200, headers: { "Content-Type": "application/json" } }),
  ]) {
    const { call, log } = setup({ page });
    const res = await call("/", { accept: "text/markdown" });
    const want = page();
    assert.equal(res.status, want.status);
    assert.equal(res.headers.get("content-type"), want.headers.get("content-type"));
    assert.equal(res.headers.get("vary"), "Accept");
    assert.equal(await res.text(), await want.text());
    assert.deepEqual([log.next, log.converted], [1, 0]);
  }
});

test("a conversion error returns the original HTML and logs the reason; next() runs once", async () => {
  const { call, log } = setup({ convert: async () => { throw new Error("turndown blew up"); } });
  const res = await call("/", { accept: "text/markdown" });
  assert.equal(res.status, 200);
  assert.equal(res.headers.get("content-type"), "text/html; charset=UTF-8");
  assert.equal(res.headers.get("vary"), "Accept");
  assert.equal(await res.text(), HTML);
  assert.equal(log.next, 1);
  assert.match(log.errors.join("\n"), /turndown blew up/);
});

test("an unexpected error passes the request through instead of failing it", async () => {
  const { call, log } = setup({ page: () => { throw new Error("origin hiccup"); } });
  assert.equal(await call("/", { accept: "text/markdown" }), undefined);
  assert.match(log.errors.join("\n"), /origin hiccup/);
});

test("an empty conversion is treated as an error, not served as an empty page", async () => {
  const { call } = setup({ convert: async () => "  \n" });
  const res = await call("/", { accept: "text/markdown" });
  assert.equal(await res.text(), HTML);
});

test("HEAD from an agent gets the Markdown headers and no body", async () => {
  const twin = "# Learn\n";
  let s = setup({ twins: { "/learn/index.md": md(twin) } });
  let res = await s.call("/learn/", { accept: "text/markdown", method: "HEAD" });
  assertMarkdownHeaders(res, twin);
  assert.equal(await res.text(), "");

  // No twin: the HTML is fetched with GET (a HEAD has no body to convert).
  s = setup();
  res = await s.call("/", { accept: "text/markdown", method: "HEAD" });
  assertMarkdownHeaders(res, "# Hi\n");
  assert.equal(await res.text(), "");
  assert.deepEqual(s.log.fetched.map((f) => [f.url, f.accept]), [[ORIGIN + "/", "text/html"]]);
  assert.equal(s.log.next, 0);
});
