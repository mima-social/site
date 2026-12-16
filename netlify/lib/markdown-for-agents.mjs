// Markdown for agents (#62): the logic behind netlify/edge-functions/markdown.ts.
//
// No Deno and no npm imports here, so Node can import this file and
// tests/markdown-for-agents.test.mjs can test it. The edge function supplies
// the two things that need a runtime: `fetch` and the HTML-to-Markdown
// `convert` (Turndown).

// Sections whose pages are content. A section with Markdown twins needs only
// its line here (and its `[[edge_functions]]` entry in netlify.toml):
//   /<section>/                -> /<section>/index.md   (when `indexTwin`)
//   /<section>/<slug>/         -> /<section>/<slug>.md
//   /<section>/<group>/<slug>/ -> /<section>/<group>/<slug>.md
// A twin that isn't there (404) is not an error: the handler converts the
// HTML page instead. Any other failure (5xx, another non-OK status, a thrown
// fetch, a body that is not Markdown) is logged and the agent gets the HTML
// page unchanged.
const SECTIONS = {
  learn: { indexTwin: true },   // learn-src/build.py: /learn/<slug>.md, /learn/topics/<slug>.md
  guides: { indexTwin: true },  // learn-src/build.py: /guides/<slug>.md
  labs: { indexTwin: false },   // #47: /labs/<slug>.md, /labs/drafts/<slug>.md, no index twin
};

const SLUG = /^[a-z0-9]+(?:-[a-z0-9]+)*$/;

// "/learn/topics/reading/" -> ["learn", "topics", "reading"]. null unless the
// path is "/" or a page in a known section. This is an allowlist: every
// other path the site serves (assets, /app-shots, /oauth, /api, repo files,
// anything with a file extension) is never content.
function pageSegments(pathname) {
  if (typeof pathname !== "string" || !pathname.startsWith("/")) return null;
  if (pathname === "/") return [];
  const segments = pathname.slice(1).replace(/\/$/, "").split("/");
  if (segments.length > 3 || !Object.hasOwn(SECTIONS, segments[0])) return null;
  return segments.every((s) => SLUG.test(s)) ? segments : null;
}

/** True for the pages an agent may get as Markdown: "/" and the section pages. */
export function isContentPage(pathname) {
  return pageSegments(pathname) !== null;
}

/** The path of a page's hand-built Markdown twin, or null when it has none. */
export function twinFor(pathname) {
  const segments = pageSegments(pathname);
  if (!segments || segments.length === 0) return null;
  if (segments.length === 1) return SECTIONS[segments[0]].indexTwin ? `/${segments[0]}/index.md` : null;
  return `/${segments.join("/")}.md`;
}

/** True when the Accept header lists text/markdown with q > 0. Wildcards don't count. */
export function wantsMarkdown(accept) {
  if (!accept) return false;
  return accept.split(",").some((part) => {
    const [type, ...params] = part.split(";").map((s) => s.trim().toLowerCase());
    if (type !== "text/markdown") return false;
    const q = params.find((p) => p.startsWith("q="));
    return q === undefined || Number(q.slice(2)) > 0; // NaN > 0 is false
  });
}

/** The rough token count sent as X-Markdown-Tokens. */
export function estimateTokens(text) {
  return Math.ceil(text.length / 4);
}

const isMarkdown = (res) => /^text\/markdown\b/i.test(res.headers.get("content-type") || "");
const isHtml = (res) => /^text\/html\b/i.test(res.headers.get("content-type") || "");

// Add `Vary: Accept` to an agent's response that could not become Markdown,
// changing nothing else.
function varyOnAccept(res) {
  const vary = res.headers.get("vary") || "";
  if (/(^|,)\s*(accept|\*)\s*(,|$)/i.test(vary)) return res;
  try {
    res.headers.append("Vary", "Accept");
    return res;
  } catch {
    // Immutable headers (a response straight from fetch): copy it.
    const copy = new Response(res.body, res);
    copy.headers.append("Vary", "Accept");
    return copy;
  }
}

function markdownResponse(body, source, method) {
  return new Response(method === "HEAD" ? null : body, {
    status: 200,
    headers: {
      "Content-Type": "text/markdown; charset=utf-8",
      "X-Markdown-Tokens": String(estimateTokens(body)),
      "X-Markdown-Source": source, // "twin" or "html": which path produced it
      "Content-Signal": "ai-train=yes, search=yes, ai-input=yes",
      "Vary": "Accept",
      "X-Robots-Tag": "noindex",
      "Cache-Control": "public, max-age=0, must-revalidate",
    },
  });
}

/**
 * Build the edge function's handler.
 *   fetch(url, init)        fetches from this site (the twin, or the page for a HEAD)
 *   convert(html, baseUrl)  turns a page's HTML into Markdown
 * The handler returns undefined to leave a request alone, which Netlify
 * treats the same as `context.next()`.
 */
export function createHandler({ fetch, convert, logError = console.error }) {
  // Whatever goes wrong, the visitor still gets the page: an uncaught error
  // here would otherwise be Netlify's error page.
  return async function markdownForAgents(request, context) {
    try {
      return await handle(request, context);
    } catch (err) {
      logError("markdown: unexpected error, passing the request through:", err?.message || err);
    }
  };

  async function handle(request, context) {
    const url = new URL(request.url);
    if (request.method !== "GET" && request.method !== "HEAD") return;
    if (!isContentPage(url.pathname)) return;

    // Browsers and everything else are left alone completely. netlify.toml
    // already keeps them away (it runs this only when Accept mentions
    // text/markdown), so this catches what its pattern lets through, such as
    // `text/markdown;q=0`. Passing a response through here, even unchanged,
    // makes Netlify weaken its ETag, and a revalidating browser then gets the
    // whole page again instead of a 304. `Vary: Accept` comes from _headers.
    if (!wantsMarkdown(request.headers.get("accept"))) return;

    // 1. The twin, where the section has one. Only a 404 moves on to the
    // conversion; any other failure gets the page as it is.
    const twin = twinFor(url.pathname);
    if (twin) {
      let problem;
      try {
        // No Accept header from the client here: the twin is a static file.
        const res = await fetch(new URL(twin, url), { headers: { Accept: "text/plain, */*" } });
        if (res.ok && isMarkdown(res)) {
          const body = await res.text();
          if (body.trim()) return markdownResponse(body, "twin", request.method);
          problem = "it is empty";
        } else if (res.status !== 404) {
          problem = res.ok
            ? `its Content-Type is ${JSON.stringify(res.headers.get("content-type") || "")}, not text/markdown`
            : `HTTP ${res.status}`;
        }
      } catch (err) {
        problem = err?.message || String(err);
      }
      if (problem !== undefined) {
        logError(`markdown: twin ${twin} failed (${problem}), serving the HTML unchanged`);
        return varyOnAccept(await context.next());
      }
    }

    // 2. No twin: convert the HTML page. context.next() runs once; a HEAD has
    // no body to convert, so its page is fetched with GET instead.
    let page;
    try {
      page = request.method === "HEAD"
        ? await fetch(url, { headers: { Accept: "text/html" } })
        : await context.next();
    } catch (err) {
      logError(`markdown: could not get ${url.pathname}:`, err?.message || err);
      return;
    }
    if (!page.ok || !isHtml(page)) {
      return request.method === "HEAD" ? varyOnAccept(await context.next()) : varyOnAccept(page);
    }

    const html = await page.text();
    try {
      const body = await convert(html, url.href);
      if (!body || !body.trim()) throw new Error("the conversion came out empty");
      return markdownResponse(body, "html", request.method);
    } catch (err) {
      logError(`markdown: could not convert ${url.pathname}, serving the HTML:`, err?.message || err);
      if (request.method === "HEAD") return varyOnAccept(await context.next());
      // The body was read (and decoded) above, so rebuild the response from it.
      const headers = new Headers(page.headers);
      headers.delete("content-encoding");
      headers.delete("content-length");
      return varyOnAccept(new Response(html, { status: page.status, headers }));
    }
  }
}
