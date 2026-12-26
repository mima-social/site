// The Turndown conversion (#62), run on snippets of the site's own HTML.
//
// netlify/lib/html-to-markdown.mjs imports Turndown and deno-dom by URL, which
// only Deno can resolve. Run all snippets through the real converter in
// one Deno child process. On a computer without Deno the tests are skipped.
// In CI (the CI environment variable is set) they are never skipped: the
// `checks` workflow installs Deno, and a missing Deno fails the tests.
import test from "node:test";
import { readFileSync } from "node:fs";
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";

const LIB = new URL("../netlify/lib/html-to-markdown.mjs", import.meta.url).href;
const BASE = "https://www.mima.social/";
const hasDeno = spawnSync("deno", ["--version"]).status === 0;
const skip = hasDeno || process.env.CI ? false : "Deno is not installed";

// The made-up card must stay made up: no name from the landing page's
// testimonials may appear in this file.
test("the testimonial fixtures use no real person's name", async () => {
  const { readFile } = await import("node:fs/promises");
  const page = await readFile(new URL("../index.html", import.meta.url), "utf8");
  const self = await readFile(new URL(import.meta.url), "utf8");
  const names = [...page.matchAll(/<cite>(?:<a [^>]*>)?([^<]+)/g)].map((m) => m[1].trim());
  assert.ok(names.length >= 4, "found no testimonials on the landing page");
  for (const name of names) {
    assert.ok(!self.includes(name), `the test uses the real name ${name}`);
    assert.ok(!self.includes(name.toLowerCase().replace(/ /g, "-")), `the test uses ${name}'s photo or link`);
  }
});

function convert(bodies) {
  const script = `
    import { htmlToMarkdown } from ${JSON.stringify(LIB)};
    const pages = await new Response(Deno.stdin.readable).json();
    const results = {};
    for (const [name, html] of Object.entries(pages)) {
      results[name] = htmlToMarkdown(html, ${JSON.stringify(BASE)});
    }
    console.log(JSON.stringify(results));
  `;
  const pages = {};
  for (const [name, body] of Object.entries(bodies)) {
    pages[name] = `<!doctype html><html><head><title>Mima</title></head><body><h1>Mima</h1>${body}</body></html>`;
  }
  const run = spawnSync("deno", ["eval", script], {
    input: JSON.stringify(pages),
    encoding: "utf8",
  });
  assert.equal(run.error, undefined, `could not start Deno: ${run.error?.message}`);
  assert.equal(run.status, 0, run.stderr);
  return JSON.parse(run.stdout);
}

// A testimonial card with the same markup as the landing page's "What people
// are saying" section. The person, role and quote are made up: the real
// quotes stay on the landing page (tests/test_testimonials.py).
const VOICE = `
  <figure class="voice">
    <figcaption><img class="face" src="site-assets/people/example-person.webp" alt="Photo of Juno Marchetti" width="88" height="88" loading="lazy"><span><cite><a href="https://example.com/juno">Juno Marchetti</a></cite><span class="role">Head of Tea at Kettleworks</span></span></figcaption>
    <blockquote><p>My mornings are quieter now.</p></blockquote>
  </figure>`;

let results;
function markdown() {
  if (results) return results;
  const page = readFileSync(new URL("../learn/post-video-bluesky-mastodon-x-linkedin-substack/index.html", import.meta.url), "utf8");
  const table = page.match(/<div class="table-wrap"><table>[\s\S]*?<\/table><\/div>/)?.[0];
  assert.ok(table, "the page has no table");
  results = convert({
    voice: VOICE,
    names: `<p>As <cite>Juno Marchetti</cite> said, it is calm.</p><p><cite>Tomas Bright</cite></p>`,
    table,
    pipe: "<table><tr><th>A</th><th>B</th></tr><tr><td>x | y</td><td>one<br>two</td></tr></table>",
  });
  return results;
}

test("a testimonial's name and role are on separate lines", { skip }, () => {
  const md = markdown().voice;
  assert.doesNotMatch(md, /\)Head of Tea at Kettleworks/, "the role runs into the name");
  // The name's link ends its line with a Markdown line break (two spaces);
  // the role has the next line to itself.
  assert.match(md, /\[Juno Marchetti\]\(https:\/\/example\.com\/juno\) {2}\nHead of Tea at Kettleworks\n/);
  assert.match(md, /^> My mornings are quieter now\.$/m);
});

test("a name with nothing after it gets no line break", { skip }, () => {
  const md = markdown().names;
  assert.match(md, /^As Juno Marchetti said, it is calm\.$/m);
  assert.match(md, /^Tomas Bright$/m);
});

// The video limits table on a real Learn page. Each cell used to come out as
// a paragraph of its own; it must stay a Markdown table.
test("a table stays a Markdown table with its header, rows and cells", { skip }, () => {
  const md = markdown().table;
  const rows = md.split("\n").filter((line) => line.startsWith("|"));
  assert.deepEqual(rows, [
    "| Network | Formats | Longest | Largest file |",
    "| --- | --- | --- | --- |",
    "| Bluesky | MP4, MOV, WebM, MPEG | 3 minutes | 100 MB |",
    "| LinkedIn | MP4 | 15 minutes (3 seconds at least) | 512 MB |",
    "| Mastodon | MP4, MOV, WebM | No limit in Mima | 99 MB |",
    "| Substack | MP4, WebM | 15 minutes | 512 MB |",
    "| X | MP4, MOV | 2 minutes 20 seconds | 512 MB |",
  ]);
  assert.doesNotMatch(md, /^Network$/m, "a header cell is a paragraph of its own");
});

test("a pipe or a line break in a cell does not break the table", { skip }, () => {
  const md = markdown().pipe;
  assert.match(md, /^\| A \| B \|\n\| --- \| --- \|\n\| x \\\| y \| one two \|$/m);
});
