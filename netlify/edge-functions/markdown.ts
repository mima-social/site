// Markdown for agents (#62).
//
// A request that sends `Accept: text/markdown` gets Markdown instead of HTML,
// so an AI agent spends far fewer tokens on the page. Every other request
// never reaches this function (netlify.toml runs it only when Accept mentions
// text/markdown); _headers adds `Vary: Accept` to those pages.
//
//   1. A page with a hand-built Markdown twin (Learn, Guides) gets the twin.
//   2. A page with no twin (the landing page), or whose twin is missing
//      (404), gets its HTML converted with Turndown.
//   3. Anything else, and any error (a twin that fails in any other way
//      included), gets the normal response.
//
// Try it (add -I to see only the headers):
//   curl -H "Accept: text/markdown" https://www.mima.social/learn/mcp-server-bluesky-x-linkedin-mastodon/
//
// Add or remove paths: edit the `[[edge_functions]]` entries in netlify.toml,
// and the matching `Vary: Accept` rules in _headers.
// A new section with Markdown twins also needs one line in SECTIONS, in
// netlify/lib/markdown-for-agents.mjs. A path outside SECTIONS (and "/") is
// never converted, whatever netlify.toml says.
//
// Test locally: `netlify dev`, then the same curl against
// http://localhost:8888/... The logic is unit-tested in Node:
//   node --test "tests/**/*.test.mjs"
import { createHandler } from "../lib/markdown-for-agents.mjs";
import { htmlToMarkdown } from "../lib/html-to-markdown.mjs";

// If the function itself fails (at load, or past a limit), Netlify carries on
// and serves the page as if the function were not there. The paths and the
// Accept condition are in netlify.toml; Netlify merges the two.
export const config = { onError: "bypass" };

export default createHandler({
  fetch: (url: URL, init?: RequestInit) => fetch(url, init),
  convert: htmlToMarkdown,
});
