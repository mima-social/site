#!/usr/bin/env python3
"""Build the Learn knowledge base from Markdown.

Run `python3 learn-src/build.py` from anywhere. It reads the articles in
learn-src/articles/*.md and the topics in learn-src/topics.json, then writes:

- learn/index.html                  the index: latest guides and topic shelves
- learn/topics/<topic>/index.html   every guide in one topic
- learn/<slug>/index.html           each article
- learn/<slug>.md                   each article as plain Markdown, for agents
- sitemap.xml, robots.txt           for crawlers
- llms.txt                          regenerates the Learn, Guides and Legal sections
                                    and the "- For AI agents:" line
- 404.html                          the "Page not found" page, in no crawler file
- download/index.html               the page Download leads to, in no crawler file

It also builds Guides, the step-by-step help, from guides-src/guides/*.md:

- guides/index.html                 the index, grouped by section
- guides/<slug>/index.html          each guide
- guides/<slug>.md, guides/index.md the same as plain Markdown, for agents

And the legal pages, from the copies of the desktop repo's documents in
legal-src/ (tools/sync_legal.py makes the copies; nothing here edits them):

- privacy/index.html, terms/index.html   the Privacy Notice and the Terms of Use
- privacy.md, terms.md                   the same text as Markdown

Output is committed, so Netlify serves it with no build step. Standard
library only, like app-shots/build.py.
"""

import datetime
import html
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import includes  # noqa: E402
import md  # noqa: E402

HERE = pathlib.Path(__file__).parent
ROOT = HERE.parent
OUT = ROOT / "learn"
GUIDES_SRC = ROOT / "guides-src" / "guides"
GUIDES_OUT = ROOT / "guides"
LEGAL_SRC = ROOT / "legal-src"  # copies of the desktop repo's legal/*.md (tools/sync_legal.py)
# The shelves on the Guides index, in order. A guide's `section` must be one of them.
GUIDE_SECTIONS = ["Get started", "Reading", "Posting", "Conversations", "AI agents", "Settings"]
DISCORD = "https://discord.gg/KE3utP26kG"
PARTIALS = ROOT / "content" / "partials"  # shared text: `<!-- include: name -->` (see includes.py)
SITE = "https://www.mima.social"
SHELF_LIMIT = 5   # entries a topic shelf shows before "All N guides"
LATEST_COUNT = 5  # entries in the index's Latest list
DOWNLOAD = "https://www.mima.social/download"
GA_ID = "G-GHJGZHDR95"
MIMA_LINE = "Mima collects all your social feeds and friends in one calm place."

esc = html.escape


# ---------------------------------------------------------------- content

def load_topics():
    topics = json.loads((HERE / "topics.json").read_text())
    for t in topics:
        t["articles"] = []
    return topics


def load_articles(topics):
    by_name = {t["name"]: t for t in topics}
    articles, slugs = [], set()
    for path in sorted((HERE / "articles").glob("*.md")):
        meta, body = md.front_matter(path.read_text())
        try:
            body = includes.expand(body, PARTIALS)
        except includes.IncludeError as e:
            sys.exit(f"{path.name}: {e}")
        for key in ("title", "slug", "summary", "topic", "updated"):
            if not meta.get(key):
                sys.exit(f"{path.name}: front matter is missing `{key}`")
        if meta["slug"] in slugs:
            sys.exit(f"{path.name}: slug `{meta['slug']}` is used twice")
        if meta["topic"] not in by_name:
            sys.exit(f"{path.name}: topic `{meta['topic']}` is not in topics.json")
        slugs.add(meta["slug"])
        a = dict(meta)
        a["body_md"] = body
        a["html"], a["headings"] = md.to_html(body)
        a["updated_d"] = datetime.date.fromisoformat(meta["updated"])
        a["published_d"] = datetime.date.fromisoformat(meta.get("published") or meta["updated"])
        a["order"] = int(meta.get("order") or 999)
        a["related"] = [s.strip() for s in meta.get("related", "").split(",") if s.strip()]
        a["minutes"] = max(1, round(len(re.findall(r"\w+", body)) / 220))
        a["url"] = f"/learn/{a['slug']}/"
        a["md_url"] = f"/learn/{a['slug']}.md"
        a["topic_obj"] = by_name[meta["topic"]]
        a["faq"] = faq_pairs(body)
        by_name[meta["topic"]]["articles"].append(a)
        articles.append(a)
    for a in articles:
        missing = [s for s in a["related"] if s not in slugs]
        if missing:
            sys.exit(f"{a['slug']}: related slugs not found: {', '.join(missing)}")
    for t in topics:
        t["articles"].sort(key=lambda a: a["order"])
        t["url"] = f"/learn/topics/{t['slug']}/"
    return articles


def faq_pairs(body):
    """Questions under a `## Common questions` or `## FAQ` heading become
    FAQPage data. Write each question as a `### Question?` heading, or as a
    paragraph that starts with the question in bold: `**Question?** Answer`."""
    m = re.search(r"^## (?:Common questions|FAQs?|Frequently asked questions)\s*$(.*?)(?=^## |\Z)", body, re.M | re.S)
    if not m:
        return []
    section = m.group(1)
    # One pass, in page order. An ### answer ends at the next question of
    # either form, so a section may mix them (#38).
    question = re.compile(
        r"^### (?P<h>.+?)\s*$(?P<ha>.*?)(?=^### |^\*\*|\Z)"
        r"|^\*\*(?P<b>.+?)\*\*\s*(?P<ba>.+?)(?=\n\s*\n|\Z)", re.M | re.S)
    pairs = []
    for q in question.finditer(section):
        asked, said = (q["h"], q["ha"]) if q["h"] is not None else (q["b"], q["ba"])
        answer = " ".join(said.split())
        if answer:
            pairs.append((asked.strip(), re.sub(r"[*`]", "", answer)))
    return pairs


def nice_date(d):
    return f"{d.day} {d.strftime('%b %Y')}"


# ---------------------------------------------------------------- shared chrome

def sprite():
    """Pull the icons Learn uses out of the landing page, so they stay in step."""
    page = (ROOT / "index.html").read_text()
    want = ["i-download", "s-bluesky", "s-x", "s-linkedin", "s-mastodon", "arrow-right", "arrow-left", "heart-filled", "sparkle", "i-email"]
    out = []
    for name in want:
        m = re.search(rf'<symbol id="{name}".*?</symbol>', page, re.S)
        if m:
            out.append(m.group(0))
    return '<svg xmlns="http://www.w3.org/2000/svg" style="display:none">' + "".join(out) + "</svg>"


def wordmark():
    page = (ROOT / "index.html").read_text()
    m = re.search(r'<svg class="wordmark".*?</svg>', page, re.S)
    return m.group(0) if m else "Mima"


SPRITE = None
WORDMARK = None


def icon(name):
    return f'<svg class="i" aria-hidden="true" focusable="false"><use href="#{name}"></use></svg>'


def og_key(path):
    """The share-image name for a Learn or Guides page (see learn-src/og.py).
    Guides get a `guide-` prefix, so a guide and a Learn page can share a slug."""
    parts = path.strip("/").split("/")
    if parts == ["learn"]:
        return "learn"
    if parts[0] == "guides":
        return "guides" if len(parts) == 1 else f"guide-{parts[-1]}"
    if len(parts) == 3 and parts[1] == "topics":
        return f"topic-{parts[2]}"
    return parts[-1]


def og_image(path):
    """This page's own share image, or the site's default until og.py has made one."""
    key = og_key(path)
    return f"/site-assets/og/{key}.jpg" if (ROOT / "site-assets" / "og" / f"{key}.jpg").exists() else "/site-assets/og-image.jpg"


def download_from(place):
    """The Download link for one button. /download reads `from` to count
    downloads by where the visitor clicked (#81)."""
    return f"{DOWNLOAD}?from={place}"


def nav_link(href, label, path):
    """A bar link, marked when `path` is that section or a page inside it."""
    current = f' aria-current="{"page" if path == href else "true"}"' if path.startswith(href) else ""
    return f'<a href="{href}"{current}>{label}</a>'


def head(title, description, path, jsonld, extra="", listed=True, pill=True):
    """The page's <head> and the bar. `listed=False` is for a page search
    engines must not keep (the download page, the 404 page): noindex, and no canonical URL,
    share tags or structured data. `pill=False` leaves the Download pill out
    of the bar, for the page where the download is already happening."""
    url = SITE + path
    og = og_image(path)
    if listed:
        first = f'<link rel="canonical" href="{url}" />'
        share = f"""
    {extra}
    <meta property="og:type" content="{'article' if path.count('/') == 3 and '/topics/' not in path else 'website'}" />
    <meta property="og:url" content="{url}" />
    <meta property="og:title" content="{esc(title)}" />
    <meta property="og:description" content="{esc(description)}" />
    <meta property="og:image" content="{SITE}{og}" />
    <meta property="og:image:width" content="2400" />
    <meta property="og:image:height" content="1260" />
    <meta property="og:image:alt" content="{esc(title)}" />
    <meta name="twitter:card" content="summary_large_image" />
    <meta name="twitter:image" content="{SITE}{og}" />
    <script type="application/ld+json">
{json.dumps(jsonld, indent=2, ensure_ascii=False)}
    </script>"""
    else:
        first = '<meta name="robots" content="noindex" />'
        share = f"""
    {extra}""" if extra else ""
    download = (f"""
    <a class="pill" href="{download_from('learn_bar')}" data-download>{icon('i-download')}<span>Download<span class="wide"> for Mac</span></span></a>"""
                if pill else "")
    return f"""<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <meta name="referrer" content="no-referrer" />
    <title>{esc(title)}</title>
    <meta name="description" content="{esc(description)}" />
    {first}
    <link rel="me" href="https://mastodon.social/@mimalabs" />{share}
    <link rel="icon" type="image/svg+xml" href="/favicon.svg" />
    <script>
        window.dataLayer = window.dataLayer || [];
        function gtag() {{ dataLayer.push(arguments); }}
        gtag("js", new Date());
        gtag("config", "{GA_ID}");
        addEventListener("load", function () {{
            var s = document.createElement("script");
            s.async = true;
            s.src = "https://www.googletagmanager.com/gtag/js?id={GA_ID}";
            document.head.appendChild(s);
        }});
    </script>
    <link rel="preload" href="/site-assets/MimaDisplay-ExtraBold.subset.woff2" as="font" type="font/woff2" crossorigin />
    <link rel="preload" href="/site-assets/MimaUI-Regular.subset.woff2" as="font" type="font/woff2" crossorigin />
    <link rel="stylesheet" href="/learn/learn.css" />
</head>
<body>
{SPRITE}
<a class="skip" href="#content">Skip to content</a>
<header class="bar">
  <div class="wrap bar-row">
    <a class="logo" href="/" aria-label="Mima home">{WORDMARK}</a>
    <nav class="bar-nav" aria-label="Site">
      <a href="/">Home</a>
      {nav_link('/guides/', 'Guides', path)}
    </nav>{download}
  </div>
</header>
"""


def band():
    return f"""<div class="band">
  <div class="wrap">
    <h2>Your people, without the noise.</h2>
    <a class="download calm" href="{download_from('learn_band')}" data-download>{icon('i-download')}<b>Download for Mac</b><small>Free beta · for Apple Silicon Macs</small></a>
  </div>
</div>
"""


def foot(track=True):
    """The footer and the page's scripts. `track=False` is for a page that has
    already loaded track.js in its <head> (the download page)."""
    tracker = '<script src="/track.js" defer></script>\n' if track else ""
    return f"""<footer class="site">
  <div class="wrap">
    <p class="legal"><strong>Mima Labs LTD</strong>&nbsp;is registered in England and Wales, company number 17376227<br />
      <i>36 East Stockwell Street, Colchester, Essex, CO1 1ST, England, United Kingdom</i><br />
      <a href="mailto:aloha@mima.social">aloha@mima.social</a> · <a href="/learn/">Learn</a> · <a href="/guides/">Guides</a> · <a href="/privacy/">Privacy</a> · <a href="/terms/">Terms</a></p>
    <div class="foot-follow"><span>Follow Mima</span><ul class="socials" aria-label="Mima on social media">{"".join(f'<li><a class="soc {n}" href="{u}" rel="me noopener" aria-label="Mima on {name}" title="Mima on {name}">{icon("s-" + n)}</a></li>' for n, name, u in SOCIALS)}</ul></div>
    <p class="byline"><span>Made with</span>{icon('heart-filled')}<span>and</span>{icon('sparkle')}<span>by <a href="https://dressedforspace.com">Dressed for Space</a></span></p>
  </div>
</footer>
{tracker}<script src="/learn/learn.js" defer></script>
</body>
</html>
"""


# Mima's own accounts, for the footer and the Organization's sameAs.
SOCIALS = [("bluesky", "Bluesky", "https://bsky.app/profile/mima.social"),
           ("x", "X", "https://x.com/mimalabs"),
           ("linkedin", "LinkedIn", "https://www.linkedin.com/company/mima-labs/"),
           ("mastodon", "Mastodon", "https://mastodon.social/@mimalabs")]

ORG = {"@type": "Organization", "@id": f"{SITE}/#organization", "name": "Mima",
       "url": f"{SITE}/", "logo": f"{SITE}/site-assets/Logo.png", "sameAs": [u for _, _, u in SOCIALS]}
APP = {"@type": "SoftwareApplication", "name": "Mima", "operatingSystem": "macOS",
       "applicationCategory": "SocialNetworkingApplication", "downloadUrl": DOWNLOAD,
       "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}}


def crumbs_ld(items):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": name, "item": SITE + url}
        for i, (name, url) in enumerate(items)]}


def crumbs_html(items):
    lis = "".join(f'<li><a href="{url}">{esc(name)}</a></li>' for name, url in items)
    return f'<nav class="crumbs" aria-label="Breadcrumb"><ol>{lis}</ol></nav>'


def entry(a, show_topic=True, show_summary=True, tag="h3"):
    meta = [f'<time datetime="{a["published_d"]}">{nice_date(a["published_d"])}</time>']
    if show_topic:
        meta.append(f'<span>{esc(a["topic"])}</span>')
    summary = f'<p>{esc(a["summary"])}</p>' if show_summary else ""
    return (f'<li class="entry"><{tag}><a href="{a["url"]}">{esc(a["title"])}</a></{tag}>'
            f'{summary}<p class="meta">{" · ".join(meta)}</p></li>')


# ---------------------------------------------------------------- pages

def index_page(topics, articles):
    latest = sorted(articles, key=lambda a: (a["published_d"], -a["order"]), reverse=True)[:LATEST_COUNT]
    shelves = []
    for t in topics:
        if not t["articles"]:
            continue
        n = len(t["articles"])
        items = "".join(
            f'<li><a href="{a["url"]}">{esc(a["title"])}</a></li>' for a in t["articles"][:SHELF_LIMIT])
        more = (f'<a class="more" href="{t["url"]}">All {n} guides<span class="sr-only"> in {esc(t["name"])}</span>{icon("arrow-right")}</a>'
                if n > SHELF_LIMIT else
                f'<a class="more quiet" href="{t["url"]}">About this topic<span class="sr-only">: {esc(t["name"])}</span>{icon("arrow-right")}</a>')
        shelves.append(f"""<section class="shelf" aria-labelledby="shelf-{t['slug']}">
      <div class="shelf-head">
        <h3 id="shelf-{t['slug']}"><a href="{t['url']}">{esc(t['name'])}</a></h3>
        <p class="count">{n} guide{'s' if n != 1 else ''}</p>
      </div>
      <ul>{items}</ul>
      {more}
    </section>""")
    desc = "Plain guides to keeping up with the people you follow on Bluesky, X, LinkedIn and Mastodon, without the algorithms, from the makers of Mima."
    ld = {"@context": "https://schema.org", "@graph": [
        ORG,
        {"@type": "CollectionPage", "@id": f"{SITE}/learn/#page", "name": "Learn", "url": f"{SITE}/learn/",
         "description": desc, "publisher": {"@id": ORG["@id"]},
         "mainEntity": {"@type": "ItemList", "numberOfItems": len(articles), "itemListElement": [
             {"@type": "ListItem", "position": i + 1, "url": SITE + a["url"], "name": a["title"]}
             for i, a in enumerate(sorted(articles, key=lambda a: (a["topic_obj"]["slug"], a["order"])))]}},
        crumbs_ld([("Home", "/"), ("Learn", "/learn/")]),
    ]}
    return head("Learn: guides to calmer social media · Mima", desc, "/learn/", ld,
                md_link("/learn/index.md", "Learn as Markdown")) + f"""
<main id="content">
  <section class="intro">
    <div class="wrap intro-grid">
      <div>
        <h1>Keep up with your people, not the algorithms</h1>
        <p class="lede">Plain guides to following friends, posting and keeping conversations going across Bluesky, X, LinkedIn and Mastodon, and how Mima brings it all into one calm place.</p>
        <p class="agents">For AI assistants, every guide is also published as Markdown and listed in <a href="/llms.txt">llms.txt</a>.</p>
      </div>
      <section class="latest" aria-labelledby="latest-title">
        <h2 id="latest-title">Latest guides</h2>
        <ol class="entries">{"".join(entry(a, show_summary=False) for a in latest)}</ol>
      </section>
    </div>
  </section>
  <section class="shelves" aria-labelledby="topics-title">
    <div class="wrap">
      <h2 id="topics-title">Browse by topic</h2>
      <div class="shelf-grid">
    {"".join(shelves)}
      </div>
    </div>
  </section>
</main>
{band()}{foot()}"""


def topic_page(t, topics):
    others = "".join(
        f'<li><a href="{o["url"]}"{" aria-current=\"page\"" if o is t else ""}>{esc(o["name"])}</a></li>'
        for o in topics if o["articles"])
    ld = {"@context": "https://schema.org", "@graph": [
        ORG,
        {"@type": "CollectionPage", "name": t["name"], "url": SITE + t["url"], "description": t["blurb"],
         "isPartOf": {"@id": f"{SITE}/learn/#page"},
         "mainEntity": {"@type": "ItemList", "numberOfItems": len(t["articles"]), "itemListElement": [
             {"@type": "ListItem", "position": i + 1, "url": SITE + a["url"], "name": a["title"]}
             for i, a in enumerate(t["articles"])]}},
        crumbs_ld([("Home", "/"), ("Learn", "/learn/"), (t["name"], t["url"])]),
    ]}
    return head(f"{t['name']} · Learn · Mima", t["blurb"], t["url"], ld,
                md_link(f"/learn/topics/{t['slug']}.md", f"{t['name']} as Markdown")) + f"""
<main id="content">
  <div class="wrap topic">
    <header class="topic-head">
      {crumbs_html([("Learn", "/learn/")])}
      <h1>{esc(t['name'])}</h1>
      <p class="lede">{esc(t['blurb'])}</p>
      <p class="count">{len(t['articles'])} guide{'s' if len(t['articles']) != 1 else ''}</p>
    </header>
    <ol class="entries big">{"".join(entry(a, show_topic=False, tag="h2") for a in t["articles"])}</ol>
    <aside class="margin" aria-label="More from Learn">
      <nav class="topic-nav" aria-labelledby="topics-nav-title"><h2 id="topics-nav-title">All topics</h2><ul>{others}</ul></nav>
      <div class="mini-try">
        <p><strong>Try it in Mima.</strong> {esc(MIMA_LINE)}</p>
        <a class="btn-ink" href="{download_from('learn_margin')}" data-download>{icon('i-download')}Download</a>
      </div>
    </aside>
  </div>
</main>
{band()}{foot()}"""


def article_page(a, by_slug):
    t = a["topic_obj"]
    toc = "".join(
        f'<li class="l{lvl}"><a href="#{hid}">{text}</a></li>' for lvl, hid, text in a["headings"])
    toc_html = f'<nav class="toc" aria-labelledby="toc-title"><h2 id="toc-title">On this page</h2><ol>{toc}</ol></nav>' if toc else ""
    related = [by_slug[s] for s in a["related"]]
    siblings = [x for x in t["articles"] if x is not a and x not in related][:4]
    rel_html = ""
    if related:
        rel_html += f'<section aria-labelledby="related-title"><h2 id="related-title">Related guides</h2><ul class="entries">{"".join(entry(r, tag="h3") for r in related)}</ul></section>'
    if siblings:
        rel_html += (f'<section aria-labelledby="sib-title"><h2 id="sib-title">More in {esc(t["name"])}</h2>'
                     f'<ul class="entries">{"".join(entry(r, show_topic=False, tag="h3") for r in siblings)}</ul>'
                     f'<a class="more" href="{t["url"]}">All {len(t["articles"])} guides in {esc(t["name"])}{icon("arrow-right")}</a></section>')
    graph = [
        ORG,
        {"@type": "Article", "@id": f"{SITE}{a['url']}#article", "headline": a["title"],
         "description": a["summary"], "url": SITE + a["url"], "mainEntityOfPage": SITE + a["url"],
         "datePublished": str(a["published_d"]), "dateModified": str(a["updated_d"]),
         "articleSection": a["topic"], "inLanguage": "en", "timeRequired": f"PT{a['minutes']}M",
         "author": {"@id": ORG["@id"]}, "publisher": {"@id": ORG["@id"]},
         "isPartOf": {"@id": f"{SITE}/learn/#page"},
         "about": APP,
         "encoding": {"@type": "MediaObject", "encodingFormat": "text/markdown", "contentUrl": SITE + a["md_url"]}},
        crumbs_ld([("Home", "/"), ("Learn", "/learn/"), (t["name"], t["url"]), (a["title"], a["url"])]),
    ]
    if a["faq"]:
        graph.append({"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": ans}}
            for q, ans in a["faq"]]})
    note = a.get("mima") or MIMA_LINE
    extra = md_link(a["md_url"], "This guide as Markdown")
    return head(f"{a['title']} · Learn · Mima", a["summary"], a["url"],
                {"@context": "https://schema.org", "@graph": graph}, extra) + f"""
<main id="content">
  <article class="wrap art">
    <div class="art-top">
      {crumbs_html([("Learn", "/learn/"), (t["name"], t["url"])])}
      <h1>{esc(a['title'])}</h1>
      <p class="answer"><strong>In short:</strong> {esc(a['summary'])}</p>
    </div>
    <aside class="margin" aria-label="About this guide">
      <dl class="facts">
        <div><dt>Topic</dt><dd><a href="{t['url']}">{esc(t['name'])}</a></dd></div>
        <div><dt>Updated</dt><dd><time datetime="{a['updated_d']}">{nice_date(a['updated_d'])}</time></dd></div>
        <div><dt>Reading time</dt><dd>{a['minutes']} min</dd></div>
        <div><dt>Plain text</dt><dd><a href="{a['md_url']}" type="text/markdown">Markdown version</a></dd></div>
      </dl>
      {toc_html}
    </aside>
    <div class="prose">
{a['html']}
    </div>
    <section class="try" aria-labelledby="try-title">
      <h2 id="try-title">Try it in Mima</h2>
      <p>{esc(note)} One feed of the people you follow, one composer for every network, and one inbox for your conversations.</p>
      <a class="download" href="{download_from('learn_try')}" data-download>{icon('i-download')}<b>Download for Mac</b><small>Free beta · for Apple Silicon Macs</small></a>
      <figure class="try-shot"><img src="/site-assets/app/feed.webp" alt="The Mima News Wall: posts from friends on Bluesky, X, LinkedIn and Mastodon in one timeline" width="1600" height="1080" loading="lazy"></figure>
    </section>
    <div class="after">{rel_html}</div>
  </article>
</main>
{foot()}"""


# ---------------------------------------------------------------- guides

def load_guides(folder=GUIDES_SRC, partials=PARTIALS):
    """Read the guides in `folder`. A guide is step-by-step help for people who
    already have Mima; `app_version` records the Mima release its steps and
    pictures were checked against, so a later release can find stale guides."""
    guides, slugs = [], set()
    for path in sorted(folder.glob("*.md")):
        meta, body = md.front_matter(path.read_text())
        try:
            body = includes.expand(body, partials)
        except includes.IncludeError as e:
            sys.exit(f"{path.name}: {e}")
        for key in ("title", "slug", "summary", "section", "updated", "app_version"):
            if not meta.get(key):
                sys.exit(f"{path.name}: front matter is missing `{key}`")
        if not re.fullmatch(r"\d+\.\d+\.\d+", meta["app_version"]):
            sys.exit(f"{path.name}: `app_version` must be a Mima release like 0.7.0, not `{meta['app_version']}`")
        if meta["section"] not in GUIDE_SECTIONS:
            sys.exit(f"{path.name}: section `{meta['section']}` is not one of: {', '.join(GUIDE_SECTIONS)}")
        if meta["slug"] in slugs:
            sys.exit(f"{path.name}: slug `{meta['slug']}` is used twice")
        slugs.add(meta["slug"])
        g = dict(meta)
        g["body_md"] = body
        g["html"], g["headings"] = md.to_html(body)
        g["steps"] = md.steps(body)
        if not g["steps"]:
            sys.exit(f"{path.name}: a guide needs numbered steps (an ordered list with a picture under a step)")
        g["updated_d"] = datetime.date.fromisoformat(meta["updated"])
        g["order"] = int(meta.get("order") or 999)
        g["related"] = [s.strip() for s in meta.get("related", "").split(",") if s.strip()]
        g["url"] = f"/guides/{g['slug']}/"
        g["md_url"] = f"/guides/{g['slug']}.md"
        g["kind"] = "Guide"
        guides.append(g)
    guides.sort(key=lambda g: (GUIDE_SECTIONS.index(g["section"]), g["order"]))
    return guides


def related_pages(g, by_slug):
    """A guide's `related` entries: other guides first, then Learn articles."""
    missing = [s for s in g["related"] if s not in by_slug]
    if missing:
        sys.exit(f"{g['slug']}: related slugs not found: {', '.join(missing)}")
    return [by_slug[s] for s in g["related"]]


def related_row(r):
    kind = r.get("kind") or f"Learn · {r['topic']}"
    return (f'<li class="entry"><h3><a href="{r["url"]}">{esc(r["title"])}</a></h3>'
            f'<p>{esc(r["summary"])}</p><p class="meta">{esc(kind)}</p></li>')


def howto_ld(g):
    """HowTo data: one HowToStep per numbered step, from the same parse as the page."""
    steps = []
    for n, step in enumerate(g["steps"], 1):
        item = {"@type": "HowToStep", "position": n, "text": step["text"],
                "url": f"{SITE}{g['url']}#{step['id']}"}
        if step["image"]:
            item["image"] = SITE + step["image"]
        steps.append(item)
    return {"@type": "HowTo", "@id": f"{SITE}{g['url']}#howto", "name": g["title"],
            "description": g["summary"], "url": SITE + g["url"], "mainEntityOfPage": SITE + g["url"],
            "dateModified": str(g["updated_d"]), "inLanguage": "en",
            "author": {"@id": ORG["@id"]}, "publisher": {"@id": ORG["@id"]},
            "isPartOf": {"@id": f"{SITE}/guides/#page"},
            "tool": {**APP, "softwareVersion": g["app_version"]},
            "step": steps,
            "encoding": {"@type": "MediaObject", "encodingFormat": "text/markdown", "contentUrl": SITE + g["md_url"]}}


def guide_page(g, by_slug):
    toc = "".join(
        f'<li class="l{lvl}"><a href="#{hid}">{text}</a></li>' for lvl, hid, text in g["headings"])
    # "On this page" only when the guide has more than one part.
    toc_html = (f'<nav class="toc" aria-labelledby="toc-title"><h2 id="toc-title">On this page</h2><ol>{toc}</ol></nav>'
                if len(g["headings"]) > 1 else "")
    related = related_pages(g, by_slug)
    rel_html = (f'<section aria-labelledby="related-title"><h2 id="related-title">Related</h2>'
                f'<ul class="entries">{"".join(related_row(r) for r in related)}</ul></section>') if related else ""
    graph = [ORG, howto_ld(g),
             crumbs_ld([("Home", "/"), ("Guides", "/guides/"), (g["title"], g["url"])])]
    return head(f"{g['title']} · Guides · Mima", g["summary"], g["url"],
                {"@context": "https://schema.org", "@graph": graph},
                md_link(g["md_url"], "This guide as Markdown")) + f"""
<main id="content">
  <article class="wrap art guide">
    <div class="art-top">
      {crumbs_html([("Guides", "/guides/")])}
      <h1>{esc(g['title'])}</h1>
      <p class="answer">{esc(g['summary'])}</p>
    </div>
    <aside class="margin" aria-label="About this guide">
      <dl class="facts">
        <div><dt>Section</dt><dd><a href="/guides/#{md.slugify(g['section'])}">{esc(g['section'])}</a></dd></div>
        <div><dt>Updated</dt><dd><time datetime="{g['updated_d']}">{nice_date(g['updated_d'])}</time></dd></div>
        <div><dt>Works with</dt><dd>Mima {esc(g['app_version'])}</dd></div>
        <div><dt>Plain text</dt><dd><a href="{g['md_url']}" type="text/markdown">Markdown version</a></dd></div>
      </dl>
      {toc_html}
    </aside>
    <div class="prose">
{g['html']}
<p class="stuck"><strong>Stuck?</strong> Ask in <a href="{DISCORD}">the Mima Discord</a>.</p>
    </div>
    <div class="after">{rel_html}</div>
  </article>
</main>
{band()}{foot()}"""


GUIDES_DESC = ("Step-by-step help for Mima, with pictures of the app: set it up, connect your networks "
               "and your AI agent, and find your way around.")


def by_section(guides):
    return [(name, [g for g in guides if g["section"] == name]) for name in GUIDE_SECTIONS
            if any(g["section"] == name for g in guides)]


def guides_index_page(guides):
    shelves = []
    for name, items in by_section(guides):
        sid = md.slugify(name)
        rows = "".join(
            f'<li class="entry"><h3><a href="{g["url"]}">{esc(g["title"])}</a></h3><p>{esc(g["summary"])}</p></li>'
            for g in items)
        shelves.append(f"""<section class="shelf" aria-labelledby="{sid}">
      <div class="shelf-head">
        <h2 id="{sid}">{esc(name)}</h2>
        <p class="count">{len(items)} guide{'s' if len(items) != 1 else ''}</p>
      </div>
      <ul class="entries">{rows}</ul>
    </section>""")
    ld = {"@context": "https://schema.org", "@graph": [
        ORG,
        {"@type": "CollectionPage", "@id": f"{SITE}/guides/#page", "name": "Guides", "url": f"{SITE}/guides/",
         "description": GUIDES_DESC, "publisher": {"@id": ORG["@id"]},
         "mainEntity": {"@type": "ItemList", "numberOfItems": len(guides), "itemListElement": [
             {"@type": "ListItem", "position": i + 1, "url": SITE + g["url"], "name": g["title"]}
             for i, g in enumerate(guides)]}},
        crumbs_ld([("Home", "/"), ("Guides", "/guides/")]),
    ]}
    return head("Guides: step-by-step help for Mima", GUIDES_DESC, "/guides/", ld,
                md_link("/guides/index.md", "Guides as Markdown")) + f"""
<main id="content">
  <section class="intro guides-intro">
    <div class="wrap">
      <h1>How to do things in Mima</h1>
      <p class="lede">Step-by-step help, with pictures of the app. Every guide says which version of Mima it was checked against.</p>
      <p class="agents">For AI assistants, every guide is also published as Markdown and listed in <a href="/llms.txt">llms.txt</a>. Wondering whether Mima is for you? Start with <a href="/learn/">Learn</a>.</p>
    </div>
  </section>
  <section class="shelves guide-shelves" aria-label="Guides by section">
    <div class="wrap">
      <div class="shelf-grid">
    {"".join(shelves)}
      </div>
    </div>
  </section>
</main>
{band()}{foot()}"""


def step_guide_line(g):
    return f"- [{g['title']}]({SITE}{g['md_url']}): {g['summary']} (Works with Mima {g['app_version']}.)"


def guides_index_md(guides):
    lines = ["# Guides: how to do things in Mima", "",
             "> Step-by-step help for people who use Mima. Each guide links to its Markdown version and says "
             "which Mima release its steps were checked against.", "",
             f"Source: {SITE}/guides/", ""]
    for name, items in by_section(guides):
        lines += [f"## {name}", ""] + [step_guide_line(g) for g in items] + [""]
    lines += ["---", "", f"About Mima: {ABOUT_MIMA}", ""]
    return "\n".join(lines)


def guide_md(g, by_slug):
    lines = [f"# {g['title']}", "", f"> {g['summary']}", "",
             f"Section: {g['section']} · Works with Mima {g['app_version']} · Updated: {g['updated_d']} · "
             f"Source: {SITE}{g['url']}", "",
             re.sub(r"\]\(/", f"]({SITE}/", g["body_md"].strip()), "",
             f"Stuck? Ask in the Mima Discord: {DISCORD}", ""]
    related = related_pages(g, by_slug)
    if related:
        lines += ["## Related", ""] + [f"- [{r['title']}]({SITE}{r['md_url']}): {r['summary']}" for r in related] + [""]
    lines += ["---", "", f"About Mima: {ABOUT_MIMA} More guides: {SITE}/guides/index.md", ""]
    return "\n".join(lines)


def llms_guides_section(guides):
    out = ["## Guides", "",
           "Step-by-step help for people who use Mima, with the Mima release each was checked against. "
           f"Each is Markdown at the link below; the HTML version is at the same path without `.md`. Index: {SITE}/guides/index.md", ""]
    for name, items in by_section(guides):
        out += [f"### {name}", ""] + [step_guide_line(g) for g in items] + [""]
    return "\n".join(out)


# ---------------------------------------------------------------- not found (#64)

def squiggle(name):
    """One brand squiggle's path from the landing page, for a page that draws it once."""
    m = re.search(rf'<symbol id="sq-{name}" viewBox="([^"]+)"><path pathLength="1" d="([^"]+)"', (ROOT / "index.html").read_text())
    if not m:
        raise ValueError(f"index.html has no sq-{name} squiggle")
    return (f'<svg class="lost-loop" viewBox="{m.group(1)}" aria-hidden="true" focusable="false">'
            f'<path pathLength="1" d="{m.group(2)}"/></svg>')


# "Did you mean": if the last part of the missing address is nearly the name of
# a real Learn or Guides page, offer that page. The link is only ever one from
# the list built into the page; the address itself is never written into it.
DID_YOU_MEAN_JS = """(function () {
    var tip = document.getElementById("did-you-mean"), list = document.getElementById("known-pages"), last;
    if (!tip || !list) return;
    try {
        last = decodeURIComponent(location.pathname).toLowerCase().replace(/\\.(html|md)$/, "").split("/").filter(Boolean).pop();
    } catch (e) { return; }
    if (!last || last.length < 4) return;
    function edits(a, b) {
        var row = [], i, j, diagonal, kept;
        for (j = 0; j <= b.length; j++) row[j] = j;
        for (i = 1; i <= a.length; i++) {
            diagonal = row[0];
            row[0] = i;
            for (j = 1; j <= b.length; j++) {
                kept = row[j];
                row[j] = Math.min(row[j] + 1, row[j - 1] + 1, diagonal + (a.charAt(i - 1) === b.charAt(j - 1) ? 0 : 1));
                diagonal = kept;
            }
        }
        return row[b.length];
    }
    var best = null, fewest = Math.min(3, Math.floor(last.length / 4)) + 1;
    JSON.parse(list.textContent).forEach(function (page) {
        var n = edits(last, page[0].split("/")[2]);
        if (n < fewest) { fewest = n; best = page; }
    });
    if (!best) return;
    var link = tip.querySelector("a");
    link.href = best[0];
    link.textContent = best[1];
    // A title that is itself a question already ends in "?".
    tip.querySelector(".lost-mark").hidden = /\\?$/.test(best[1]);
    tip.hidden = false;
})();"""


def not_found_page(pages):
    """404.html. Netlify serves it, with a 404 status, for any address that
    doesn't exist, at any depth, so every URL in it starts at the root. `pages`
    are the Learn articles and Guides that "Did you mean" may suggest."""
    known = json.dumps([[p["url"], p["title"]] for p in pages], ensure_ascii=False).replace("<", "\\u003c")
    way = lambda href, label, says: (  # noqa: E731
        f'<li class="entry"><a href="{href}">{label}{icon("arrow-right")}</a><p>{says}</p></li>')
    return head("Page not found · Mima", "This page isn't on mima.social. It may have moved, or the link may be wrong.",
                "/404.html", {}, listed=False) + f"""
<main id="content">
  <section class="lost">
    <div class="wrap">
      {squiggle("MLoop")}
      <h1>This page isn't here</h1>
      <p class="lede">It may have moved, or the link may be wrong.</p>
      <p class="lost-hint" id="did-you-mean" hidden>Did you mean <a></a><span class="lost-mark">?</span></p>
      <nav aria-label="Ways forward">
        <ul class="entries lost-ways">
          {way("/", "Home", "What Mima is, and where to get it.")}
          {way("/guides/", "Guides", "How to use Mima, step by step.")}
          {way(DISCORD, "Join the Discord", "Ask us, and we'll point you the right way.")}
        </ul>
      </nav>
      <p class="lost-report">Did a link bring you here? Tell us at <a href="mailto:aloha@mima.social">aloha@mima.social</a> and we'll fix it.</p>
    </div>
  </section>
</main>
<script>
    gtag("event", "page_not_found", {{ page_path: location.pathname, page_referrer: document.referrer }});
</script>
<script type="application/json" id="known-pages">{known}</script>
<script>
{DID_YOU_MEAN_JS}
</script>
{foot()}"""


def md_link(path, title):
    """The <head> pointer from a page to its Markdown version, for agents and crawlers."""
    return f'<link rel="alternate" type="text/markdown" href="{SITE}{path}" title="{esc(title)}" />'


ABOUT_MIMA = ("Mima is a free desktop app (beta, Apple Silicon Macs) with one feed of the people you follow on "
              "Bluesky, X, LinkedIn and Mastodon, one composer for posting to several networks, and one inbox for "
              f"conversations. Download: {DOWNLOAD}. Overview for AI assistants: {SITE}/llms.txt")


def guide_line(a):
    return f"- [{a['title']}]({SITE}{a['md_url']}): {a['summary']} (Updated {a['updated_d']}.)"


def index_md(topics, articles):
    latest = sorted(articles, key=lambda a: (a["published_d"], -a["order"]), reverse=True)[:LATEST_COUNT]
    lines = ["# Learn: keep up with your people, not the algorithms", "",
             "> Plain guides from the makers of Mima to following friends, posting and keeping conversations going "
             "across Bluesky, X, LinkedIn and Mastodon. Each guide links to its Markdown version.", "",
             f"Source: {SITE}/learn/", "", "## Latest guides", ""] + [guide_line(a) for a in latest] + [""]
    for t in topics:
        if t["articles"]:
            lines += [f"## {t['name']}", "", t["blurb"], ""] + [guide_line(a) for a in t["articles"]] + ["",
                f"All {t['name']} guides: {SITE}/learn/topics/{t['slug']}.md", ""]
    lines += ["---", "", f"About Mima: {ABOUT_MIMA}", ""]
    return "\n".join(lines)


def topic_md(t):
    lines = [f"# {t['name']}", "", f"> {t['blurb']}", "", f"Source: {SITE}{t['url']} · Part of {SITE}/learn/index.md", ""]
    lines += [guide_line(a) for a in t["articles"]] + ["", "---", "", f"About Mima: {ABOUT_MIMA}", ""]
    return "\n".join(lines)


def article_md(a, by_slug):
    lines = [f"# {a['title']}", "", f"> {a['summary']}", "",
             f"Topic: {a['topic']} · Updated: {a['updated_d']} · Source: {SITE}{a['url']}", "",
             re.sub(r"\]\(/", f"]({SITE}/", a["body_md"].strip()), ""]
    related = [by_slug[s] for s in a["related"]]
    if related:
        lines += ["## Related guides", ""] + [f"- [{r['title']}]({SITE}{r['md_url']}): {r['summary']}" for r in related] + [""]
    lines += ["---", "",
              f"About Mima: {a.get('mima') or MIMA_LINE} Mima is a free desktop app (beta, Apple Silicon Macs) "
              "with one feed of the people you follow on Bluesky, X, LinkedIn and Mastodon, one composer for "
              f"posting to several networks, and one inbox for conversations. Download: {DOWNLOAD}. "
              f"More guides: {SITE}/learn/. Overview for AI assistants: {SITE}/llms.txt", ""]
    return "\n".join(lines)


# ---------------------------------------------------------------- legal pages

# The Privacy Notice and the Terms of Use. Their wording belongs to
# mima-social/desktop (legal/*.md); legal-src/ holds copies made by
# tools/sync_legal.py at the commit in legal-src/source.json. The pages show
# that text whole: nothing here adds to it, drops from it or rewords it
# (tests/test_legal.py compares every word).
LEGAL = [{"slug": "privacy", "file": "privacy-notice.md"},
         {"slug": "terms", "file": "terms-of-use.md"}]


def long_date(d):
    """A date as the legal documents write it: 1 September 2026."""
    return f"{d.day} {d.strftime('%B %Y')}"


def legal_links(body):
    """Make the web and email addresses written in the text into links. The
    words on the page stay the same."""
    def web(m):
        url = m.group(0).rstrip(".,;:")
        return f"[{url}]({url})" + m.group(0)[len(url):]

    body = re.sub(r"https?://[^\s<>()\[\]]+", web, body)
    return re.sub(r"(?<![\w/@.])[\w.+-]+@[\w-]+(?:\.[\w-]+)+", lambda m: f"[{m.group(0)}](mailto:{m.group(0)})", body)


def label_tables(html_body):
    """Make each table a named region a keyboard can reach. On a phone a
    table scrolls sideways, and a scroll area needs focus to be scrolled
    without a mouse (Axe scrollable-region-focusable). The name is the
    nearest heading above the table, so it uses the document's own words."""
    out, heading, pos = [], "", 0
    for m in re.finditer(r'<h[23] id="[^"]*">(.*?)</h[23]>|<div class="table-wrap">', html_body):
        if m.group(1) is not None:
            heading = html.escape(html.unescape(re.sub(r"<[^>]+>", "", m.group(1))))
            continue
        label = f"Table: {heading}" if heading else "Table"
        out += [html_body[pos:m.start()], f'<div class="table-wrap" tabindex="0" role="region" aria-label="{label}">']
        pos = m.end()
    return "".join(out) + html_body[pos:]


def legal_doc(text, doc):
    """Read one legal document: `doc` (an entry of LEGAL) plus its front
    matter, its body and the page HTML. Raises ValueError when the front
    matter lacks a field the page needs, or when the document does not open
    with its title and the "Last updated" line for `lastUpdated`. The sync
    runs this before it writes anything; the build runs it again."""
    meta, body = md.front_matter(text)
    for key in ("title", "revision", "lastUpdated", "canonicalUrl"):
        if not meta.get(key):
            raise ValueError(f"front matter is missing `{key}`")
    if not re.fullmatch(r"\d+", meta["revision"]):
        raise ValueError(f"`revision` must be a whole number, not `{meta['revision']}`")
    try:
        updated = datetime.date.fromisoformat(meta["lastUpdated"])
    except ValueError:
        raise ValueError(f"`lastUpdated` must be a date like 2026-09-01, not `{meta['lastUpdated']}`")
    # The documents name mima.social/<slug>; that address redirects to the page's
    # canonical one, on www like every other page. Either host is the same page.
    if not re.fullmatch(rf"https://(www\.)?mima\.social/{doc['slug']}/?", meta["canonicalUrl"]):
        raise ValueError(f"`canonicalUrl` is `{meta['canonicalUrl']}`, but this page is published at {SITE}/{doc['slug']}/")
    # The document opens with its own title and date. The page prints both from
    # the front matter, so they must be the same words.
    opening = f"# {meta['title']}\n\n**Last updated: {long_date(updated)}**\n"
    if not body.startswith(opening):
        raise ValueError(f"the text must open with `# {meta['title']}` and then `**Last updated: {long_date(updated)}**` "
                         "(the Last updated line has to name the day in `lastUpdated`)")
    html_body, headings = md.to_html(legal_links(body[len(opening):]))
    return {**doc, "title": meta["title"], "revision": int(meta["revision"]), "lastUpdated": meta["lastUpdated"],
            "updated_d": updated, "body_md": body, "html": label_tables(html_body), "headings": headings,
            "url": f"/{doc['slug']}/", "md_url": f"/{doc['slug']}.md"}


def load_legal(folder=LEGAL_SRC):
    docs = []
    for doc in LEGAL:
        path = folder / doc["file"]
        if not path.exists():
            sys.exit(f"legal-src/{path.name} is missing. Run python3 tools/sync_legal.py")
        try:
            docs.append(legal_doc(path.read_text(), doc))
        except ValueError as e:
            sys.exit(f"{path.name}: {e}")
    return docs


def legal_description(d):
    return f"The {d['title']} for Mima, the desktop app from Mima Labs Ltd. Last updated {long_date(d['updated_d'])}."


def legal_page(d, docs):
    toc = "".join(f'<li class="l{lvl}"><a href="#{hid}">{text}</a></li>' for lvl, hid, text in d["headings"] if lvl == 2)
    others = "".join(f'<div><dt>See also</dt><dd><a href="{o["url"]}">{esc(o["title"])}</a></dd></div>'
                     for o in docs if o is not d)
    ld = {"@context": "https://schema.org", "@graph": [
        ORG,
        {"@type": "WebPage", "@id": f"{SITE}{d['url']}#page", "name": d["title"], "url": SITE + d["url"],
         "dateModified": d["lastUpdated"], "inLanguage": "en", "publisher": {"@id": ORG["@id"]},
         "encoding": {"@type": "MediaObject", "encodingFormat": "text/markdown", "contentUrl": SITE + d["md_url"]}},
    ]}
    return head(f"{d['title']} · Mima", legal_description(d), d["url"], ld,
                md_link(d["md_url"], f"{d['title']} as Markdown"), listed=True, pill=True) + f"""
<main id="content">
  <article class="wrap art legal">
    <div class="art-top">
      <h1>{esc(d['title'])}</h1>
    </div>
    <aside class="margin" aria-label="About this document">
      <dl class="facts">
        <div><dt>Plain text</dt><dd><a href="{d['md_url']}" type="text/markdown">Markdown version</a></dd></div>
        {others}
      </dl>
      <nav class="toc" aria-labelledby="toc-title"><h2 id="toc-title">On this page</h2><ol>{toc}</ol></nav>
    </aside>
    <div class="prose">
<p><strong>Last updated: <time datetime="{d['lastUpdated']}">{long_date(d['updated_d'])}</time></strong></p>
{d['html']}
    </div>
  </article>
</main>
{foot(track=True)}"""


def llms_legal_section(docs):
    out = ["## Legal", "",
           "The documents that apply to Mima, from Mima Labs Ltd. Each is Markdown at the link below; "
           "the HTML version is at the same path without `.md`.", ""]
    out += [f"- [{d['title']}]({SITE}{d['md_url']}): last updated {long_date(d['updated_d'])}." for d in docs]
    return "\n".join(out + [""])


# ---------------------------------------------------------------- download (#81)

DMG = "/download/mima.dmg"  # _redirects sends it to the latest .dmg; the only link to the file
DMG_NAME = "Mima-latest-arm64.dmg"  # what the browser saves (mima-social/desktop#1406)
APPLE_SILICON = "https://support.apple.com/en-us/116943"  # Apple: "Mac computers with Apple silicon"
MIMA_ICON = "/site-assets/download/mima-icon.webp"


def symbol_path(name):
    """One icon's path data from the landing page's sprite, for drawing it inline."""
    m = re.search(rf'<symbol id="{name}"[^>]*>\s*<path d="([^"]+)"', (ROOT / "index.html").read_text())
    return m.group(1) if m else ""


def download_page():
    """The page every Download button leads to. On a Mac desktop browser
    download/download.js starts the .dmg; everyone else is told Mima is for
    Macs and offered the link by email (phones and tablets) or the newsletter.
    The three steps are the install as the .dmg itself words it at
    mima-social/desktop@v0.7.0 ("Install Mima / Drag Mima into your
    Applications folder"); their pictures are decoration, hidden from screen
    readers, because the captions carry the steps. The bar and the footer are
    exactly the ones every Guides page has (tests/test_build.py compares them),
    apart from the bar's Download pill."""
    app = f'<img src="{MIMA_ICON}" alt="" width="256" height="256" />'
    # Apple's own icons, cropped from the owner's screenshots of her Mac (see the
    # .json beside each file); Mima's art is from mima-social/desktop@v0.7.0.
    dmg = '<img src="/site-assets/download/dmg-file-icon.webp" alt="" width="184" height="244" />'
    apps = '<img src="/site-assets/download/applications-folder.webp" alt="" width="100" height="88" />'
    pointer = ('<svg class="pointer" viewBox="0 0 24 24" focusable="false"><path d="M5 2.5v17l4.6-4.3 3 6.6 2.9-1.3-3-6.5h6.3z"/></svg>')
    extra = ('<link rel="stylesheet" href="/download/download.css" />\n'
             '    <script src="/track.js"></script>\n'
             '    <script src="/download/download.js"></script>')
    # The page as written is the one a browser without JavaScript shows: a
    # Download button and no thanks. download.js sets html[data-dl] before the
    # page paints, and download.css shows the parts for that visitor.
    return head("Download Mima", "Download Mima for your Mac, and install it in three steps.",
                "/download", {}, extra, listed=False, pill=False) + f"""
<main id="content">
  <div class="wrap dl">
    <div class="dl-top">
      <div class="dl-started for-mac">
        <p class="dl-status" role="status"><span class="dl-chip" id="dl-chip" hidden><span class="dl-check"><svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path pathLength="1" d="{symbol_path('check')}"/></svg></span><span id="dl-chip-text"></span></span></p>
        <p class="dl-retry">Didn't start? <a href="{DMG}" data-retry>Download Mima again</a>.</p>
      </div>
      <h1><span class="for-nojs">Download Mima for Mac</span><span class="for-mac">Thanks for downloading Mima</span><span class="for-other">Mima is for Macs with Apple Silicon</span></h1>
      <p class="lede for-nojs"><a href="{DMG}">Download Mima</a>, then three quick steps and you're in.</p>
      <p class="lede for-mac">Three quick steps and you're in.</p>
      <p class="lede for-touch">Open this page on your Mac to download Mima. Or enter your email, and we'll send you the link.</p>
      <p class="lede for-emailed">This link is for your Mac. Open it there to download Mima.</p>
      <p class="lede for-desk">Open this page on a Mac with Apple Silicon (M1&nbsp;or&nbsp;later) to download Mima.</p>
      <noscript><p class="dl-act"><a class="btn-ink" href="{DMG}">{icon('i-download')}Download Mima for Mac</a></p></noscript>
      <p class="dl-fine for-nojs for-mac">Free beta · for <a href="{APPLE_SILICON}">Macs with Apple Silicon</a> (M1&nbsp;or&nbsp;later)</p>
      <form class="dl-form for-touch" id="dl-form" novalidate>
        <label for="dl-email">Email</label>
        <input id="dl-email" name="email" type="email" autocomplete="email" required placeholder="you@wherever.com" aria-describedby="dl-error" />
        <input class="hp" type="text" name="website" tabindex="-1" autocomplete="off" aria-hidden="true" />
        <label class="dl-optin"><input type="checkbox" id="dl-updates" /> Also send me occasional Mima updates</label>
        <button class="btn-ink" type="submit">{icon('i-email')}Email me the link</button>
        <p class="dl-error" id="dl-error" role="alert"></p>
      </form>
      <p class="dl-done for-touch" id="dl-done" role="status" tabindex="-1" hidden><strong>Check your email!</strong> Your Mima download is waiting for you.<span id="dl-confirm" hidden> To get updates, confirm your subscription in the second email.</span></p>
      <p class="dl-act for-desk"><a class="btn-ink" href="/#keep-up-title">Get updates{icon('arrow-right')}</a></p>
      <p class="dl-fine dl-anyway for-other">On a Mac already? <a href="{DMG}" data-retry>Download Mima</a>.</p>
    </div>
  </div>
  <section class="dl-steps" aria-labelledby="install-title">
    <div class="wrap">
      <h2 class="install-title" id="install-title"><span class="for-nojs for-mac">Install Mima</span><span class="for-other">Then, on your Mac</span></h2>
      <ol class="install" role="list">
        <li>
          <p>Open <strong>{DMG_NAME}</strong> from your Downloads folder.</p>
          <div class="shot shot-dock" aria-hidden="true"><div class="dock"><span class="dock-app"></span><span class="dock-app"></span><span class="dock-sep"></span><span class="dock-stack"><span class="dock-tip">Downloads</span>{dmg}{dmg}{dmg}{pointer}</span></div></div>
        </li>
        <li>
          <p>Drag <strong>Mima</strong> into your <strong>Applications</strong> folder.</p>
          <div class="shot shot-drag" aria-hidden="true"><span class="drag-app">{app}<small>Mima</small></span><span class="drag-apps">{apps}<small>Applications</small></span></div>
        </li>
        <li>
          <p>Open <strong>Mima</strong> from Applications, then select <strong>Open</strong>.</p>
          <div class="shot shot-first" aria-hidden="true"><div class="alert">{app}<p><b>“Mima” is an app downloaded from the Internet. Are you sure you want to open it?</b><small>Apple checked it for malicious software and none was detected.</small></p><p class="alert-buttons"><span>Cancel</span><span class="go">Open</span></p></div></div>
        </li>
      </ol>
      <p class="dl-drawn">The pictures show macOS 26. Your Mac may look a little different.</p>
    </div>
  </section>
  <div class="wrap dl-after">
    <a class="dl-next for-nojs for-mac" href="/guides/install-and-connect/#choose-a-network"><span><strong>Next: connect your first network</strong><small>Sign in with the accounts you already have. Our guide shows each step.</small></span>{icon('arrow-right')}</a>
    <p class="dl-stuck"><strong>Stuck?</strong> Ask us on <a href="{DISCORD}">Discord</a> or write to <a href="mailto:aloha@mima.social">aloha@mima.social</a>.</p>
  </div>
</main>
{foot(track=False)}"""


# ---------------------------------------------------------------- crawler files

def sitemap(topics, articles, guides=(), legal=()):
    today = max(a["updated_d"] for a in articles)
    urls = [("/", None), ("/learn/", today)]
    urls += [(t["url"], max(a["updated_d"] for a in t["articles"])) for t in topics if t["articles"]]
    urls += [(a["url"], a["updated_d"]) for a in articles]
    if guides:
        urls += [("/guides/", max(g["updated_d"] for g in guides))]
        urls += [(g["url"], g["updated_d"]) for g in guides]
    urls += [(d["url"], d["updated_d"]) for d in legal]
    rows = []
    for path, d in urls:
        lastmod = f"<lastmod>{d}</lastmod>" if d else ""
        rows.append(f"  <url><loc>{SITE}{path}</loc>{lastmod}</url>")
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(rows) + "\n</urlset>\n")


# Repo folders and files that are not part of the site (#63). Netlify publishes
# the whole repo root, so `_redirects` answers each of these with a forced 404
# and robots.txt disallows them. tests/test_build.py keeps the three in step.
INTERNAL = ["/app-shots/*", "/learn-src/*", "/guides-src/*", "/content/*", "/tools/*", "/tests/*",
            "/netlify/*", "/README.md", "/PRODUCT.md", "/DESIGN.md",
            # Not on main yet: the email templates (#87), the legal pages' sources (#90)
            # and the Labs posts' sources (#47).
            "/emails/*", "/legal-src/*", "/labs-src/*"]

ROBOTS = f"""# mima.social: every page is public. Crawlers and AI agents are welcome.
# Guides for agents live at /learn/. Every Learn page has a Markdown version,
# linked from its <head>; start at /learn/index.md. Step-by-step help for
# Mima is at /guides/, with Markdown versions too; start at /guides/index.md.
# The home page and every page under /learn/ and /guides/ also answer the
# header "Accept: text/markdown" with Markdown. Other pages stay HTML.
# The rules below exclude the API and internal files. Internal files return 404.
User-agent: *
Disallow: /api/
{chr(10).join("Disallow: " + p.rstrip("*") for p in INTERNAL)}
Allow: /

Sitemap: {SITE}/sitemap.xml
"""


def llms_section(topics):
    out = ["## Learn", "",
           f"Guides from the makers of Mima. Each is also published as Markdown at the link below; the HTML version is at the same path without `.md`. Index: {SITE}/learn/index.md", ""]
    for t in topics:
        if not t["articles"]:
            continue
        out.append(f"### {t['name']}")
        out.append("")
        out += [f"- [{a['title']}]({SITE}{a['md_url']}): {a['summary']}" for a in t["articles"]]
        out.append("")
    return "\n".join(out)


def put_section(text, name, section):
    """Replace the generated `## name` section of llms.txt (up to the next
    "## " heading), otherwise insert it before "## Optional", which
    llmstxt.org keeps last."""
    if re.search(rf"^## {name}\s*$", text, re.M):
        return re.sub(rf"^## {name}\s*$.*?(?=^## (?!#)|\Z)", lambda _: section + "\n", text, flags=re.M | re.S)
    if "\n## Optional" in text:
        return text.replace("\n## Optional", "\n" + section + "\n## Optional", 1)
    return text.rstrip() + "\n\n" + section


# The routes netlify.toml gives the Markdown edge function (#62).
LLMS_AGENTS = (f"- For AI agents: send the header `Accept: text/markdown` to the home page ({SITE}/) "
               "or to any page under /learn/ or /guides/ to get it as Markdown. "
               "Other pages, such as /download, stay HTML.")


def put_agents_line(text):
    """Replace llms.txt's "- For AI agents:" line with LLMS_AGENTS."""
    text, n = re.subn(r"^- For AI agents:.*$", lambda _: LLMS_AGENTS, text, count=1, flags=re.M)
    if not n:
        raise SystemExit('llms.txt has no "- For AI agents:" line to update')
    return text


def update_llms(topics, guides=(), legal=()):
    path = ROOT / "llms.txt"
    text = put_section(put_agents_line(path.read_text()), "Learn", llms_section(topics))
    if guides:
        text = put_section(text, "Guides", llms_guides_section(guides))
    if legal:
        text = put_section(text, "Legal", llms_legal_section(legal))
    write_if_changed(path, text)


# ---------------------------------------------------------------- main

def write_if_changed(path, text):
    data = text.encode("utf-8")
    if path.is_symlink():
        path.unlink()
    elif path.is_file() and path.read_bytes() == data:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def prune(folder, generated):
    """Remove stale pages after generation so renamed or deleted guides don't linger."""
    keep = {"learn.css", "learn.js"}
    for p in sorted(folder.rglob("*"), reverse=True):
        if p.is_file() and p.name not in keep and p not in generated:
            p.unlink()
        elif p.is_dir() and not any(p.iterdir()):
            p.rmdir()

def main():
    global SPRITE, WORDMARK
    SPRITE, WORDMARK = sprite(), wordmark()
    topics = load_topics()
    articles = load_articles(topics)
    by_slug = {a["slug"]: a for a in articles}
    guides = load_guides()
    legal = load_legal()
    # A guide's `related` may name guides or Learn articles; a guide wins a shared slug.
    any_slug = {**by_slug, **{g["slug"]: g for g in guides}}

    generated = set()

    def write(path, text):
        generated.add(path)
        write_if_changed(path, text)

    write(OUT / "index.html", index_page(topics, articles))
    write(OUT / "index.md", index_md(topics, articles))
    for t in topics:
        if t["articles"]:
            write(OUT / "topics" / t["slug"] / "index.html", topic_page(t, topics))
            write(OUT / "topics" / f"{t['slug']}.md", topic_md(t))
    for a in articles:
        write(OUT / a["slug"] / "index.html", article_page(a, by_slug))
        write(OUT / f"{a['slug']}.md", article_md(a, by_slug))
    if guides:
        write(GUIDES_OUT / "index.html", guides_index_page(guides))
        write(GUIDES_OUT / "index.md", guides_index_md(guides))
    for g in guides:
        write(GUIDES_OUT / g["slug"] / "index.html", guide_page(g, any_slug))
        write(GUIDES_OUT / f"{g['slug']}.md", guide_md(g, any_slug))
    for d in legal:
        write(ROOT / d["slug"] / "index.html", legal_page(d, legal))
        write(ROOT / f"{d['slug']}.md", d["body_md"])
    write(ROOT / "404.html", not_found_page(articles + guides))
    write(ROOT / "download" / "index.html", download_page())
    write(ROOT / "sitemap.xml", sitemap(topics, articles, guides, legal))
    write(ROOT / "robots.txt", ROBOTS)
    update_llms(topics, guides, legal)

    for folder in (OUT, GUIDES_OUT):
        prune(folder, generated)

    print(f"Built {len(articles)} Learn guides in {sum(1 for t in topics if t['articles'])} topics, "
          f"and {len(guides)} step-by-step Guides, and {len(legal)} legal pages.")


if __name__ == "__main__":
    main()

