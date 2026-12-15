// The Turndown conversion (#62), run on snippets of the site's own HTML.
//
// netlify/lib/html-to-markdown.mjs imports Turndown and deno-dom by URL, which
// only Deno can resolve. So each test hands the snippet to the real converter
// in a Deno child process. On a computer without Deno the tests are skipped.
// In CI (the CI environment variable is set) they are never skipped: the
// `checks` workflow installs Deno, and a missing Deno fails the tests.
import test from "node:test";
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";

const LIB = new URL("../netlify/lib/html-to-markdown.mjs", import.meta.url).href;
const BASE = "https://www.mima.social/";
const hasDeno = spawnSync("deno", ["--version"]).status === 0;
const skip = hasDeno || process.env.CI ? false : "Deno is not installed";

function convert(body) {
  const script = `
    import { htmlToMarkdown } from ${JSON.stringify(LIB)};
    const html = await new Response(Deno.stdin.readable).text();
    await Deno.stdout.write(new TextEncoder().encode(htmlToMarkdown(html, ${JSON.stringify(BASE)})));
  `;
  const run = spawnSync("deno", ["eval", script], {
    input: `<!doctype html><html><head><title>Mima</title></head><body><h1>Mima</h1>${body}</body></html>`,
    encoding: "utf8",
  });
  assert.equal(run.error, undefined, `could not start Deno: ${run.error?.message}`);
  assert.equal(run.status, 0, run.stderr);
  return run.stdout;
}

// One card from the landing page's "What people are saying" section.
const VOICE = `
  <figure class="voice">
    <figcaption><img class="face" src="site-assets/people/sterling-chin.webp" alt="Photo of Sterling Chin" width="88" height="88" loading="lazy"><span><cite><a href="https://sterlingchin.com/">Sterling Chin</a></cite><span class="role">Founder of Sannr</span></span></figcaption>
    <blockquote><p>The board is super intuitive.</p></blockquote>
  </figure>`;

test("a testimonial's name and role are on separate lines", { skip }, () => {
  const md = convert(VOICE);
  assert.doesNotMatch(md, /\)Founder of Sannr/, "the role runs into the name");
  // The name's link ends its line with a Markdown line break (two spaces);
  // the role has the next line to itself.
  assert.match(md, /\[Sterling Chin\]\(https:\/\/sterlingchin\.com\/\) {2}\nFounder of Sannr\n/);
  assert.match(md, /^> The board is super intuitive\.$/m);
});

test("a name with nothing after it gets no line break", { skip }, () => {
  const md = convert(`<p>As <cite>Sterling Chin</cite> said, it is calm.</p><p><cite>Erica Hu</cite></p>`);
  assert.match(md, /^As Sterling Chin said, it is calm\.$/m);
  assert.match(md, /^Erica Hu$/m);
});
