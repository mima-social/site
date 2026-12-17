// Turn one of the site's HTML pages into Markdown (#62), for the pages that
// have no hand-built Markdown twin (the landing page, and any section page
// whose twin is missing). Runs in Netlify's Deno edge runtime only (Node
// cannot resolve the two imports); the Node-tested logic is in
// markdown-for-agents.mjs. Plain JavaScript, so `node --check` can parse it.
//
// Turndown needs a DOM, and its own DOM library (domino) does not work under
// Deno. So the page is parsed with deno-dom and the element handed to
// Turndown's browser build, which brings no DOM of its own.
//
// Both are URL imports with pinned versions: the site has no package.json,
// and without one Netlify's edge bundler cannot resolve `npm:` or `jsr:`.
import TurndownService from "https://esm.sh/turndown@7.2.5?target=es2022";
import { DOMParser } from "https://deno.land/x/deno_dom@v0.1.56/deno-dom-wasm.ts";

// Everything that is not the page's content: code and vector art, the site
// chrome (top bar, navigation, footer, margin notes, skip link, the lime
// closing band), forms and their live status messages, and whatever is hidden
// or is a decorative duplicate of text that is already there. Tab buttons
// stay: on the landing page the three main features are written in them.
const NOT_CONTENT = [
  "script", "style", "noscript", "svg", "template", "iframe",
  "header.bar", "nav", "footer", "aside", "a.skip", ".band",
  "form", "input", 'button:not([role="tab"])', "select", "textarea", "dialog",
  '[role="status"]', '[role="alert"]', "[hidden]", '[aria-hidden="true"]',
].join(",");

const turndown = new TurndownService({
  headingStyle: "atx",
  codeBlockStyle: "fenced",
  bulletListMarker: "-",
  emDelimiter: "*",
  hr: "---",
});

// "-   item" and "1.  item" -> "- item" and "1. item": same Markdown, fewer bytes.
turndown.addRule("listItem", {
  filter: "li",
  replacement(content, node, options) {
    const parent = node.parentNode;
    let marker = options.bulletListMarker + " ";
    if (parent?.nodeName === "OL") {
      const start = Number(parent.getAttribute("start")) || 1;
      const index = Array.prototype.indexOf.call(parent.children, node);
      marker = `${start + index}. `;
    }
    const body = content.replace(/^\n+/, "").replace(/\n+$/, "\n").replace(/\n/gm, "\n" + " ".repeat(marker.length));
    return marker + body.trimEnd() + (node.nextSibling ? "\n" : "");
  },
});

// Tables become GFM tables (Turndown alone gives each cell a paragraph of its
// own). The first row is the header row. A cell's text stays on one line, and
// a "|" in it is escaped. Only childNodes, parentNode and nodeName are used,
// which deno-dom provides.
const elements = (node) => [...node.childNodes].filter((n) => n.nodeType === 1);
const isCell = (n) => n.nodeName === "TH" || n.nodeName === "TD";
function tableOf(node) {
  let el = node.parentNode;
  while (el && el.nodeName !== "TABLE") el = el.parentNode;
  return el;
}
function firstRow(table) {
  for (const el of elements(table)) {
    if (el.nodeName === "TR") return el;
    if (el.nodeName === "THEAD" || el.nodeName === "TBODY" || el.nodeName === "TFOOT") {
      const tr = elements(el).find((n) => n.nodeName === "TR");
      if (tr) return tr;
    }
  }
  return null;
}
turndown.addRule("tableCell", {
  filter: ["th", "td"],
  replacement(content) {
    return " " + content.replace(/\s*\n\s*/g, " ").replace(/\|/g, "\\|").trim() + " |";
  },
});
turndown.addRule("tableRow", {
  filter: "tr",
  replacement(content, node) {
    let row = "|" + content + "\n";
    if (firstRow(tableOf(node)) === node) {
      row += "|" + " --- |".repeat(elements(node).filter(isCell).length) + "\n";
    }
    return row;
  },
});
turndown.addRule("tableSection", {
  filter: ["thead", "tbody", "tfoot"],
  replacement: (content) => content,
});
turndown.addRule("tableCaption", { filter: "caption", replacement: () => "" });
turndown.addRule("table", {
  filter: "table",
  replacement(content, node) {
    const caption = elements(node).find((n) => n.nodeName === "CAPTION")?.textContent.trim();
    const rows = content.split("\n").map((l) => l.trim()).filter(Boolean).join("\n");
    return "\n\n" + (caption ? caption + "\n\n" : "") + rows + "\n\n";
  },
});

/** The page's content as Markdown. `baseUrl` makes links and pictures absolute. */
export function htmlToMarkdown(html, baseUrl) {
  const doc = new DOMParser().parseFromString(html, "text/html");
  const root = doc?.body;
  if (!root) throw new Error("the page has no <body>");

  for (const el of [...root.querySelectorAll(NOT_CONTENT)]) el.remove();

  // Pictures: decorative ones (empty alt) go; the rest get an absolute URL.
  for (const img of [...root.querySelectorAll("img")]) {
    const src = img.getAttribute("src");
    if (!img.getAttribute("alt")?.trim() || !src) img.remove();
    else img.setAttribute("src", new URL(src, baseUrl).href);
  }

  // Links: absolute URLs. A link left with no words (an icon link) takes its
  // accessible name; one with no name, or that only points at "#", is dropped.
  for (const a of [...root.querySelectorAll("a")]) {
    const href = a.getAttribute("href") || "";
    const named = a.textContent.trim() || a.querySelector("img");
    const label = a.getAttribute("aria-label") || a.getAttribute("title");
    if (!href || href === "#" || (!named && !label)) {
      if (named) a.replaceWith(...a.childNodes);
      else a.remove();
      continue;
    }
    if (!named && label) a.textContent = label;
    if (!href.startsWith("#")) a.setAttribute("href", new URL(href, baseUrl).href);
    a.removeAttribute("title");
  }

  // "<b>Title</b><span>Text</span>" reads as "TitleText" once the tags are
  // gone: put a space between a label and the element that follows it.
  for (const el of [...root.querySelectorAll("b, strong, small")]) {
    if (el.nextSibling?.nodeType === 1) el.after(doc.createTextNode(" "));
  }

  // A testimonial's "<cite>Name</cite><span>Role</span>" reads as "NameRole":
  // a name that is followed by another element gets a line break after it.
  for (const el of [...root.querySelectorAll("cite")]) {
    if (el.nextSibling?.nodeType === 1) el.after(doc.createElement("br"));
  }

  const title = doc.querySelector("title")?.textContent.trim();
  const body = turndown.turndown(root).replace(/\n{3,}/g, "\n\n").trim();
  if (!body) return "";
  // A page whose content has no top heading gets its <title>.
  const head = title && !/^# /m.test(body) ? `# ${title}\n\n` : "";
  return `${head}${body}\n\nSource: ${baseUrl}\n`;
}
