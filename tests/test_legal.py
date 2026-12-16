"""Tests for the legal pages, /privacy/ and /terms/ (#89).

The wording belongs to mima-social/desktop's legal/*.md. tools/sync_legal.py
copies those files into legal-src/ at one commit, and learn-src/build.py turns
them into pages. These tests keep the three in step:

- the built page and its Markdown twin say exactly what the synced file says;
- the synced files are the ones legal-src/source.json records;
- every footer links both pages;
- the sync refuses a document whose front matter has no `revision` or
  `lastUpdated`, and writes nothing.

The plain text of the Markdown is worked out here, not with learn-src/md.py,
so a converter that drops or changes words cannot hide it.
"""

import hashlib
import html.parser
import json
import pathlib
import re
import tempfile
import unittest
import xml.etree.ElementTree as ET

import _paths
import build
import sync_legal

ROOT = _paths.ROOT
SRC = ROOT / "legal-src"
DOCS = {"privacy": "privacy-notice.md", "terms": "terms-of-use.md"}
BLOCKS = {"p", "li", "ul", "ol", "td", "th", "tr", "table", "div", "h1", "h2", "h3", "h4", "h5", "h6"}


def body_of(name):
    """The synced Markdown without its front matter."""
    text = (SRC / name).read_text()
    return text.split("\n---\n", 1)[1].lstrip("\n")


def markdown_words(body):
    """The words of a Markdown document, in order, without its markup."""
    lines = []
    for line in body.splitlines():
        if re.fullmatch(r"\|[\s|:-]+\|", line.strip()):
            continue  # a table's header rule
        line = re.sub(r"^#{1,6}\s+", "", line)
        line = re.sub(r"^\s*-\s+", "", line)
        lines.append(line.replace("|", " ").replace("**", ""))
    return " ".join(lines).split()


def markdown_headings(body):
    return [(len(m.group(1)), m.group(2).strip()) for m in re.finditer(r"^(#{1,6})\s+(.*)$", body, re.M)]


class Page(html.parser.HTMLParser):
    """The legal text of a built page: its <h1> and its `.prose` column."""

    def __init__(self, source):
        super().__init__(convert_charrefs=True)
        self.text, self.headings, self.items, self.paragraphs, self.links = [], [], 0, [], []
        self.depth = 0      # how deep inside the <h1> or the .prose <div>
        self.capture = None  # the heading or paragraph being read
        self.feed(source)
        self.close()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        inside = self.depth > 0
        if inside or tag == "h1" or (tag == "div" and "prose" in (a.get("class") or "").split()):
            if tag not in ("br", "img", "hr"):
                self.depth += 1
        if not self.depth:
            return
        if tag in BLOCKS:
            self.text.append(" ")
        if re.fullmatch(r"h[1-6]", tag):
            self.capture = [int(tag[1]), ""]
            self.headings.append(self.capture)
        if tag == "p":
            self.capture = [0, ""]
            self.paragraphs.append(self.capture)
        if tag == "li":
            self.items += 1
        if tag == "a":
            self.links.append(a.get("href"))

    def handle_endtag(self, tag):
        if not self.depth:
            return
        if tag in BLOCKS:
            self.text.append(" ")
        if tag == "p" or re.fullmatch(r"h[1-6]", tag):
            self.capture = None
        self.depth -= 1

    def handle_data(self, data):
        if self.depth:
            self.text.append(data)
            if self.capture:
                self.capture[1] += data

    def words(self):
        return "".join(self.text).split()


def built(slug):
    path = ROOT / slug / "index.html"
    if not path.exists():
        raise AssertionError(f"/{slug}/ is not built: {path} is missing")
    return path.read_text()


class NoDrift(unittest.TestCase):
    """The built pages carry the synced wording, whole and in order."""

    def test_the_page_text_is_the_markdown_text_word_for_word(self):
        for slug, name in DOCS.items():
            with self.subTest(slug):
                want = markdown_words(body_of(name))
                got = Page(built(slug)).words()
                first = next((i for i, (a, b) in enumerate(zip(want, got)) if a != b), min(len(want), len(got)))
                self.assertEqual(got, want, f"/{slug}/ differs from legal-src/{name} at word {first}: "
                                            f"page has {got[first - 4:first + 6]}, Markdown has {want[first - 4:first + 6]}")
                self.assertGreater(len(want), 2000)

    def test_headings_keep_their_order_level_and_numbering(self):
        for slug, name in DOCS.items():
            with self.subTest(slug):
                want = markdown_headings(body_of(name))
                got = [(level, " ".join(text.split())) for level, text in Page(built(slug)).headings]
                self.assertEqual(got, want)
        terms = [t for _, t in markdown_headings(body_of(DOCS["terms"]))]
        self.assertIn("1. ABOUT US AND THESE TERMS", terms)
        self.assertIn("18. GOVERNING LAW AND COURTS", terms)

    def test_every_numbered_clause_starts_its_own_paragraph(self):
        body = body_of(DOCS["terms"])
        want = re.findall(r"^(\d+\.\d+) ", body, re.M)
        got = [m.group(1) for _, text in Page(built("terms")).paragraphs
               if (m := re.match(r"(\d+\.\d+) ", text))]
        self.assertEqual(got, want)
        self.assertEqual((want[0], want[-1]), ("1.1", "18.3"))

    def test_every_list_item_is_a_list_item(self):
        for slug, name in DOCS.items():
            with self.subTest(slug):
                want = len(re.findall(r"^\s*- ", body_of(name), re.M))
                self.assertEqual(Page(built(slug)).items, want)

    def test_the_markdown_twin_is_the_synced_body_byte_for_byte(self):
        for slug, name in DOCS.items():
            with self.subTest(slug):
                self.assertEqual((ROOT / f"{slug}.md").read_text(), body_of(name))

    def test_a_changed_word_is_caught(self):
        # The check itself: one word off in the page and the comparison fails.
        want = markdown_words(body_of(DOCS["terms"]))
        changed = built("terms").replace("at least 18 years old", "at least 16 years old", 1)
        self.assertNotEqual(changed, built("terms"))
        self.assertNotEqual(Page(changed).words(), want)


class PageChrome(unittest.TestCase):
    def test_last_updated_comes_from_the_front_matter(self):
        for slug, name in DOCS.items():
            with self.subTest(slug):
                meta = build.md.front_matter((SRC / name).read_text())[0]
                day = build.long_date(build.datetime.date.fromisoformat(meta["lastUpdated"]))
                self.assertIn(f'Last updated: <time datetime="{meta["lastUpdated"]}">{day}</time>', built(slug))
        self.assertEqual(build.long_date(build.datetime.date(2026, 9, 1)), "1 September 2026")

    def test_canonical_is_on_www_like_every_other_page(self):
        # The documents give mima.social/<slug>, which redirects to www (#89).
        for slug in DOCS:
            with self.subTest(slug):
                page = built(slug)
                self.assertIn(f'<link rel="canonical" href="https://www.mima.social/{slug}/" />', page)
                self.assertIn(f'<meta property="og:url" content="https://www.mima.social/{slug}/" />', page)
                self.assertEqual(page.count('rel="canonical"'), 1)
                self.assertNotIn("noindex", page)

    def test_the_pages_use_the_guides_chrome(self):
        guide = (ROOT / "guides" / "install-and-connect" / "index.html").read_text()

        def chrome(page):
            bar = re.search(r'<header class="bar">.*?</header>', page, re.S).group(0)
            foot = re.search(r'<footer class="site">.*?</html>', page, re.S).group(0)
            return re.sub(r' aria-current="[a-z]+"', "", bar), foot

        for slug in DOCS:
            with self.subTest(slug):
                self.assertEqual(chrome(built(slug)), chrome(guide))
                self.assertIn('<link rel="stylesheet" href="/learn/learn.css" />', built(slug))

    def test_web_addresses_in_the_text_are_links(self):
        self.assertIn("https://mima.social/privacy", Page(built("terms")).links)
        self.assertIn("https://ico.org.uk/make-a-complaint/", Page(built("privacy")).links)
        self.assertIn("mailto:aloha@mima.social", Page(built("privacy")).links)


def css_rule(selector):
    """The declarations of `selector` in learn/learn.css, wherever it sits."""
    css = (ROOT / "learn" / "learn.css").read_text()
    m = re.search(r"(?:^|[}\s])" + re.escape(selector) + r"\s*\{([^}]*)\}", css, re.M)
    return m.group(1) if m else None


class Access(unittest.TestCase):
    """Review fixes for PR #90: what a keyboard needs on the legal pages."""

    def test_a_table_that_scrolls_sideways_is_a_named_focusable_region(self):
        # Axe scrollable-region-focusable at 390px: the lawful-basis table.
        wraps = re.findall(r'<div class="table-wrap[^"]*"[^>]*>', built("privacy"))
        self.assertTrue(wraps)
        for wrap in wraps:
            with self.subTest(wrap):
                self.assertIn('tabindex="0"', wrap)
                self.assertIn('role="region"', wrap)
                self.assertIn('aria-label="Table: How and why we use your personal data"', wrap)

    def test_a_focused_table_shows_the_focus_ring(self):
        # .table-wrap sets its own box-shadow, which hides the :focus-visible ring.
        rule = css_rule(".table-wrap:focus-visible")
        self.assertIsNotNone(rule, ".table-wrap:focus-visible is missing from learn.css")
        self.assertIn("var(--ring)", rule)

    def test_the_sticky_sidebar_never_runs_past_the_viewport(self):
        # At 1280x800 the On this page list ran below the window and its last
        # links could not be reached. The sidebar is capped and the list scrolls.
        css = (ROOT / "learn" / "learn.css").read_text()
        block = re.search(r"@media \(min-width: 961px\) \{(.*?)\n\}", css, re.S)
        self.assertIsNotNone(block, "no desktop-only block in learn.css")
        margin = re.search(r"\.legal \.margin \{([^}]*)\}", block.group(1))
        toc = re.search(r"\.legal \.toc \{([^}]*)\}", block.group(1))
        self.assertIsNotNone(margin)
        self.assertIsNotNone(toc)
        self.assertIn("max-height: calc(100vh - 48px)", margin.group(1))
        self.assertIn("overflow-y: auto", toc.group(1))
        self.assertIn("min-height: 0", toc.group(1))


class Footers(unittest.TestCase):
    LINKS = ('<a href="/privacy/">Privacy</a>', '<a href="/terms/">Terms</a>')

    def footer(self, page):
        return re.search(r'<footer class="site">.*?</footer>', page, re.S).group(0)

    def test_the_generated_footer_links_both_pages(self):
        for link in self.LINKS:
            self.assertIn(link, self.footer(build.foot()))

    def test_the_landing_page_footer_links_both_pages(self):
        for link in self.LINKS:
            self.assertIn(link, self.footer((ROOT / "index.html").read_text()))

    def test_every_built_page_has_both_links_in_its_footer(self):
        pages = [p for folder in ("learn", "guides", "privacy", "terms") for p in (ROOT / folder).rglob("index.html")]
        self.assertGreater(len(pages), 15)
        for page in pages:
            for link in self.LINKS:
                self.assertIn(link, self.footer(page.read_text()), str(page.relative_to(ROOT)))


class Indexing(unittest.TestCase):
    def test_the_sitemap_lists_both_pages_with_their_last_updated_date(self):
        ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        rows = {u.find("s:loc", ns).text: getattr(u.find("s:lastmod", ns), "text", None)
                for u in ET.fromstring((ROOT / "sitemap.xml").read_text()).findall("s:url", ns)}
        for slug, name in DOCS.items():
            meta = build.md.front_matter((SRC / name).read_text())[0]
            self.assertEqual(rows.get(f"https://www.mima.social/{slug}/"), meta["lastUpdated"])

    def test_llms_txt_links_both_documents(self):
        text = (ROOT / "llms.txt").read_text()
        for slug in DOCS:
            self.assertIn(f"(https://www.mima.social/{slug}.md)", text)

    def test_the_markdown_twins_are_served_as_markdown(self):
        headers = (ROOT / "_headers").read_text()
        for slug in DOCS:
            self.assertRegex(headers, rf"(?m)^/{slug}\.md\n  Content-Type: text/markdown; charset=utf-8$")


class Provenance(unittest.TestCase):
    """legal-src/source.json names the desktop commit the files came from."""

    def test_the_record_matches_the_synced_files(self):
        record = json.loads((SRC / "source.json").read_text())
        self.assertEqual(record["repo"], "mima-social/desktop")
        self.assertRegex(record["commit"], r"^[0-9a-f]{40}$")
        self.assertEqual(sorted(record["documents"]), sorted(DOCS.values()))
        for name, doc in record["documents"].items():
            raw = (SRC / name).read_bytes()
            meta = build.md.front_matter(raw.decode())[0]
            self.assertEqual(doc["path"], f"legal/{name}")
            self.assertEqual(doc["sha256"], hashlib.sha256(raw).hexdigest(), f"{name} was changed after the sync")
            self.assertEqual(doc["revision"], int(meta["revision"]))
            self.assertEqual(doc["lastUpdated"], meta["lastUpdated"])


GOOD = """---
title: Example Notice
lastUpdated: "2026-12-14"
revision: 8
canonicalUrl: "https://mima.social/privacy"
---

# Example Notice

**Last updated: 14 December 2026**

## Who we are

Us.
"""
SHA = "0123456789abcdef0123456789abcdef01234567"


class Sync(unittest.TestCase):
    def run_sync(self, texts):
        """Sync from a pretend desktop repo into a new folder; returns (folder, result or error)."""
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        out = pathlib.Path(tmp.name) / "legal-src"
        try:
            result = sync_legal.sync("main", out=out, resolve=lambda ref: (SHA, "2026-12-14T09:00:00Z"),
                                     fetch=lambda sha, path: texts[path])
        except sync_legal.SyncError as e:
            result = e
        return out, result

    def texts(self, **changed):
        texts = {"legal/privacy-notice.md": GOOD,
                 "legal/terms-of-use.md": GOOD.replace("privacy", "terms")}
        texts.update(changed)
        return texts

    def test_it_writes_the_files_as_fetched_and_records_the_commit(self):
        out, result = self.run_sync(self.texts())
        self.assertNotIsInstance(result, Exception, result)
        self.assertEqual((out / "privacy-notice.md").read_text(), GOOD)
        record = json.loads((out / "source.json").read_text())
        self.assertEqual((record["commit"], record["committedAt"]), (SHA, "2026-12-14T09:00:00Z"))
        self.assertEqual(record["documents"]["privacy-notice.md"]["revision"], 8)
        self.assertEqual(record["documents"]["privacy-notice.md"]["lastUpdated"], "2026-12-14")
        self.assertEqual(record["documents"]["terms-of-use.md"]["sha256"],
                         hashlib.sha256(GOOD.replace("privacy", "terms").encode()).hexdigest())

    def test_it_fetches_at_the_commit_not_at_the_branch(self):
        asked = []
        with tempfile.TemporaryDirectory() as tmp:
            sync_legal.sync("main", out=pathlib.Path(tmp), resolve=lambda ref: (SHA, ""),
                            fetch=lambda sha, path: asked.append(sha) or self.texts()[path])
        self.assertEqual(asked, [SHA, SHA])

    def refused(self, text, word):
        out, result = self.run_sync(self.texts(**{"legal/privacy-notice.md": text}))
        self.assertIsInstance(result, sync_legal.SyncError)
        self.assertIn(word, str(result))
        self.assertIn("privacy-notice.md", str(result))
        self.assertFalse(out.exists() and any(out.iterdir()), "a refused sync must write nothing")

    def test_it_refuses_front_matter_without_a_revision(self):
        self.refused(GOOD.replace("revision: 8\n", ""), "revision")

    def test_it_refuses_front_matter_without_last_updated(self):
        self.refused(GOOD.replace('lastUpdated: "2026-12-14"\n', ""), "lastUpdated")

    def test_it_refuses_a_document_with_no_front_matter(self):
        self.refused(GOOD.split("\n---\n", 1)[1], "front matter is missing")

    def test_it_takes_a_canonical_url_on_either_host_but_not_another_page(self):
        out, result = self.run_sync(self.texts(**{"legal/privacy-notice.md":
                                                 GOOD.replace("https://mima.social/privacy", "https://www.mima.social/privacy/")}))
        self.assertNotIsInstance(result, Exception, result)
        self.refused(GOOD.replace("https://mima.social/privacy", "https://mima.social/terms"), "canonicalUrl")

    def test_it_refuses_a_last_updated_line_that_disagrees_with_the_front_matter(self):
        self.refused(GOOD.replace("14 December 2026", "19 November 2026"), "Last updated")

    def test_a_refusal_leaves_the_files_already_there_alone(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        out = pathlib.Path(tmp.name)
        (out / "privacy-notice.md").write_text("as it was")
        with self.assertRaises(sync_legal.SyncError):
            sync_legal.sync("main", out=out, resolve=lambda ref: (SHA, ""),
                            fetch=lambda sha, path: self.texts(**{"legal/terms-of-use.md": "no front matter"})[path])
        self.assertEqual((out / "privacy-notice.md").read_text(), "as it was")


if __name__ == "__main__":
    unittest.main()
