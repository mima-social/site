"""Characterization tests for learn-src/build.py helpers."""

import datetime
import json
import re
import unittest
import xml.etree.ElementTree as ET

import _paths  # noqa: F401
import build

NS = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}


class FaqPairs(unittest.TestCase):
    def test_bold_question_paragraphs(self):
        body = ("Intro.\n\n## FAQ\n\n**Is it free?** Yes, *free*.\n\n"
                "**Mac only?** For now, `yes`.\n\n## Next\n\n**Not a question?** Outside the FAQ.\n")
        self.assertEqual(build.faq_pairs(body), [("Is it free?", "Yes, free."), ("Mac only?", "For now, yes.")])

    def test_h3_questions(self):
        body = "## Common questions\n\n### Is it free?\nYes.\n\n### Mac only?\nFor now.\n"
        self.assertEqual(build.faq_pairs(body), [("Is it free?", "Yes."), ("Mac only?", "For now.")])

    def test_mixed_forms_stay_separate_and_in_order(self):
        # #38: an ### answer used to swallow the **bold** question after it,
        # and the two forms were listed in separate passes, out of page order.
        body = ("## FAQ\n\n**First?** One.\n\n### Is it free?\nYes.\n\n"
                "**Mac only?** For now.\n\n### Last?\nEnd.\n")
        self.assertEqual(build.faq_pairs(body), [
            ("First?", "One."), ("Is it free?", "Yes."), ("Mac only?", "For now."), ("Last?", "End.")])

    def test_no_faq_section(self):
        self.assertEqual(build.faq_pairs("## Intro\n\n**Bold?** Not a FAQ.\n"), [])


class Sitemap(unittest.TestCase):
    def test_valid_xml_with_expected_urls(self):
        a1 = {"url": "/learn/one/", "updated_d": datetime.date(2026, 3, 1)}
        a2 = {"url": "/learn/two/", "updated_d": datetime.date(2026, 4, 2)}
        topics = [{"url": "/learn/topics/posting/", "articles": [a1, a2]},
                  {"url": "/learn/topics/empty/", "articles": []}]
        root = ET.fromstring(build.sitemap(topics, [a1, a2]))
        rows = [(u.find("s:loc", NS).text, getattr(u.find("s:lastmod", NS), "text", None))
                for u in root.findall("s:url", NS)]
        self.assertEqual(rows, [
            ("https://www.mima.social/", None),
            ("https://www.mima.social/learn/", "2026-04-02"),
            ("https://www.mima.social/learn/topics/posting/", "2026-04-02"),
            ("https://www.mima.social/learn/one/", "2026-03-01"),
            ("https://www.mima.social/learn/two/", "2026-04-02"),
        ])


class CrumbsLd(unittest.TestCase):
    def test_breadcrumb_list_is_valid_json_ld(self):
        ld = json.loads(json.dumps(build.crumbs_ld([("Learn", "/learn/"), ("Guide", "/learn/g/")])))
        self.assertEqual(ld["@type"], "BreadcrumbList")
        self.assertEqual(ld["itemListElement"], [
            {"@type": "ListItem", "position": 1, "name": "Learn", "item": "https://www.mima.social/learn/"},
            {"@type": "ListItem", "position": 2, "name": "Guide", "item": "https://www.mima.social/learn/g/"},
        ])


class BarAndFooter(unittest.TestCase):
    # #59: Learn is for agents, so the top bar must not link to it; the
    # footer keeps the link so agents and crawlers still reach it.
    def test_bar_nav_has_no_learn_link_and_footer_keeps_it(self):
        for path in ("/learn/", "/learn/topics/posting/", "/learn/one/", "/guides/", "/guides/one/"):
            page = build.head("T", "D", path, {})
            nav = re.search(r'<nav class="bar-nav"[^>]*>(.*?)</nav>', page, re.S)
            self.assertIsNotNone(nav, "the bar keeps its <nav class=\"bar-nav\"> element")
            self.assertNotIn('href="/learn/"', nav.group(1), path)
            self.assertIn('<a href="/">Home</a>', nav.group(1), path)
        self.assertIn('<a href="/learn/">Learn</a>', build.foot())


class NotFoundPage(unittest.TestCase):
    # #64: the 404 page. Netlify serves /404.html with a 404 status for any
    # missing path, at any depth, so these check the HTML itself.
    def setUp(self):
        self.page = build.not_found_page([{"url": "/learn/what-is-mima/", "title": "What is <Mima>?"},
                                          {"url": "/guides/install-and-connect/", "title": "Install Mima"}])
        self.main = re.search(r"<main\b.*?</main>", self.page, re.S).group(0)

    def test_title_and_noindex(self):
        self.assertIn("<title>Page not found · Mima</title>", self.page)
        self.assertIn('<meta name="robots" content="noindex" />', self.page)

    def test_no_canonical_share_tags_or_structured_data(self):
        for absent in ('rel="canonical"', "og:", "twitter:", "application/ld+json", 'rel="alternate"'):
            self.assertNotIn(absent, self.page)

    def test_other_pages_keep_their_canonical_and_stay_indexable(self):
        page = build.head("T", "D", "/learn/", {})
        self.assertIn('<link rel="canonical" href="https://www.mima.social/learn/" />', page)
        self.assertIn("application/ld+json", page)
        self.assertNotIn("noindex", page)

    def test_three_ways_forward_and_the_report_address(self):
        links = re.findall(r'<a [^>]*href="([^"]+)"', self.main)
        self.assertEqual(links, ["/", "/guides/", build.DISCORD, "mailto:aloha@mima.social"])

    def test_standard_bar_and_footer(self):
        nav = re.search(r'<nav class="bar-nav"[^>]*>(.*?)</nav>', self.page, re.S).group(1)
        self.assertIn('<a href="/">Home</a>', nav)
        self.assertIn('<a href="/guides/">Guides</a>', nav)  # not marked current
        self.assertNotIn('href="/learn/"', nav)
        self.assertIn(build.foot(), self.page)

    def test_every_url_works_at_any_depth(self):
        # The page is served at paths like /learn/old/thing/, so nothing may be relative.
        for url in re.findall(r'(?:href|src)="([^"]+)"', self.page):
            with self.subTest(url=url):
                self.assertRegex(url, r"^(/|https://|mailto:|#)")

    def test_copy_has_no_em_dash(self):
        self.assertNotIn("\u2014", self.page)

    def test_sends_the_ga_event_after_gtag_is_defined(self):
        event = self.page.index('gtag("event", "page_not_found"')
        self.assertEqual(self.page.count('"page_not_found"'), 1)
        self.assertLess(self.page.index("function gtag()"), event)
        self.assertIn("page_path: location.pathname", self.page)
        self.assertIn("page_referrer: document.referrer", self.page)

    def test_did_you_mean_gets_real_page_urls_only(self):
        (raw,) = re.findall(r'<script type="application/json" id="known-pages">(.*?)</script>', self.page, re.S)
        self.assertEqual(json.loads(raw), [["/learn/what-is-mima/", "What is <Mima>?"],
                                           ["/guides/install-and-connect/", "Install Mima"]])
        self.assertNotIn("<", raw)  # a title can't close the script element

    def test_generated_file_is_committed_and_left_out_of_crawler_files(self):
        root = build.ROOT
        built = (root / "404.html").read_text()
        self.assertIn("<title>Page not found · Mima</title>", built)
        self.assertIn('<meta name="robots" content="noindex" />', built)
        for name in ("sitemap.xml", "llms.txt"):
            self.assertNotIn("/404", (root / name).read_text(), name)
        topics = build.load_topics()
        articles = build.load_articles(topics)
        self.assertNotIn("/404", build.sitemap(topics, articles, build.load_guides()))

    def test_draws_the_landing_page_squiggle(self):
        # #67 review: the decorative loop is copied from index.html's sq-MLoop
        # symbol at build time; the build must not silently drop or break it.
        index = (build.ROOT / "index.html").read_text()
        view_box, d = re.search(r'<symbol id="sq-MLoop" viewBox="([^"]+)"><path pathLength="1" d="([^"]+)"', index).groups()
        svg = (f'<svg class="lost-loop" viewBox="{view_box}" aria-hidden="true" focusable="false">'
               f'<path pathLength="1" d="{d}"/></svg>')
        self.assertEqual(self.main.count('class="lost-loop"'), 1)
        self.assertIn(svg, self.main)
        self.assertLess(self.main.index(svg), self.main.index("<h1>"))
        self.assertIn(svg, (build.ROOT / "404.html").read_text())

    def test_a_missing_squiggle_stops_the_build(self):
        with self.assertRaises(ValueError):
            build.squiggle("NoSuchSquiggle")


if __name__ == "__main__":
    unittest.main()


# ---------------------------------------------------------------- Guides (#52)

import pathlib  # noqa: E402
import re  # noqa: E402
import tempfile  # noqa: E402

GUIDE = """---
title: Connect a thing to Mima
slug: connect-a-thing
summary: Connect a thing in two clicks.
section: AI agents
order: 1
updated: 2026-11-30
app_version: 0.7.0
---

Intro.

## Connect it

<!-- include: thing-steps -->
"""

STEPS = ("1. Open **Settings**.\n\n"
         '   ![The Settings window](/site-assets/app/a.webp "Caption one")\n'
         "2. Select **Connect**.\n"
         "3. Quit and reopen.\n\n"
         "   ![The whole flow](/site-assets/app/b.mp4)\n")


class AgentsMarkdownScope(unittest.TestCase):
    """robots.txt and llms.txt tell agents where `Accept: text/markdown` works
    (#62): only the routes netlify.toml gives the edge function, the home
    page, /learn/ and /guides/. Never "any page": /download stays HTML."""

    def assert_scoped(self, text):
        self.assertNotRegex(text, r"(?i)any page on|ask any page")
        self.assertIn("home page", text)
        self.assertIn("/learn/", text)
        self.assertIn("/guides/", text)

    def test_robots_template_names_the_markdown_routes(self):
        self.assert_scoped(build.ROBOTS.split("User-agent")[0])

    def test_llms_agents_line_is_regenerated(self):
        old = "# Mima\n\n- Made by us.\n- For AI agents: send the header `Accept: text/markdown` to any page on x.\n\n## Learn\n"
        new = build.put_agents_line(old)
        self.assertEqual(build.put_agents_line(new), new)
        line = [l for l in new.splitlines() if l.startswith("- For AI agents:")]
        self.assertEqual(len(line), 1)
        self.assert_scoped(line[0])
        self.assertIn("/download", line[0])

    def test_committed_files_are_scoped(self):
        for name in ("robots.txt", "llms.txt"):
            text = (_paths.ROOT / name).read_text()
            self.assertNotRegex(text, r"(?i)any page on|ask any page", name)


class Guides(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        root = pathlib.Path(self.tmp.name)
        self.folder, self.partials = root / "guides", root / "partials"
        self.folder.mkdir()
        self.partials.mkdir()
        (self.partials / "thing-steps.md").write_text(STEPS)

    def load(self, source=GUIDE):
        (self.folder / "01-connect-a-thing.md").write_text(source)
        return build.load_guides(self.folder, self.partials)

    def page(self):
        (g,) = self.load()
        return g, build.guide_page(g, {g["slug"]: g})

    def test_app_version_renders_works_with_row(self):
        g, page = self.page()
        self.assertIn("<div><dt>Works with</dt><dd>Mima 0.7.0</dd></div>", page)
        self.assertIn("Works with Mima 0.7.0", build.guide_md(g, {g["slug"]: g}))

    def test_missing_app_version_fails_the_build(self):
        with self.assertRaises(SystemExit) as stop:
            self.load(GUIDE.replace("app_version: 0.7.0\n", ""))
        self.assertIn("01-connect-a-thing.md", str(stop.exception))
        self.assertIn("app_version", str(stop.exception))

    def test_app_version_must_be_a_release_number(self):
        with self.assertRaises(SystemExit) as stop:
            self.load(GUIDE.replace("app_version: 0.7.0", "app_version: latest"))
        self.assertIn("app_version", str(stop.exception))

    def test_unknown_section_fails_the_build(self):
        with self.assertRaises(SystemExit) as stop:
            self.load(GUIDE.replace("section: AI agents", "section: Misc"))
        self.assertIn("section", str(stop.exception))

    def test_guide_without_steps_fails_the_build(self):
        (self.partials / "thing-steps.md").write_text("No steps here.\n")
        with self.assertRaises(SystemExit) as stop:
            self.load()
        self.assertIn("steps", str(stop.exception))

    def test_steps_from_a_partial_render_with_figures(self):
        _, page = self.page()
        self.assertEqual(page.count('<ol class="steps">'), 1)
        start = page.index('<ol class="steps">')
        steps = page[start:page.index("</ol>", start)]
        self.assertEqual(steps.count("<li"), 3)
        self.assertEqual(steps.count("<figure"), 2)
        self.assertIn('alt="The Settings window"', steps)

    def test_howto_json_ld_parses_with_one_step_per_list_item(self):
        _, page = self.page()
        (raw,) = re.findall(r'<script type="application/ld\+json">(.*?)</script>', page, re.S)
        howto = next(n for n in json.loads(raw)["@graph"] if n["@type"] == "HowTo")
        self.assertEqual(howto["name"], "Connect a thing to Mima")
        self.assertEqual([s["@type"] for s in howto["step"]], ["HowToStep"] * 3)
        self.assertEqual([s["position"] for s in howto["step"]], [1, 2, 3])
        self.assertEqual(howto["step"][0]["text"], "Open Settings.")
        self.assertEqual(howto["step"][0]["image"], "https://www.mima.social/site-assets/app/a.webp")
        self.assertEqual(howto["step"][0]["url"], "https://www.mima.social/guides/connect-a-thing/#step-1")
        self.assertNotIn("image", howto["step"][1])
        self.assertEqual(howto["step"][2]["image"], "https://www.mima.social/site-assets/app/b-poster.webp")

    def test_changing_the_partial_changes_the_guide_and_a_learn_body(self):
        # The steps exist once: the Guide and a Learn article read the same file.
        g, before = self.page()
        learn_before = build.includes.expand("## How\n\n<!-- include: thing-steps -->\n", self.partials)
        (self.partials / "thing-steps.md").write_text(STEPS.replace("Select **Connect**", "Select **Join**"))
        g, after = self.page()
        learn_after = build.includes.expand("## How\n\n<!-- include: thing-steps -->\n", self.partials)
        for old, new in ((before, after), (learn_before, learn_after)):
            self.assertIn("Connect</strong>" if old is before else "**Connect**", old)
            self.assertIn("Join</strong>" if new is after else "**Join**", new)

    def test_contents_only_when_the_guide_has_more_than_one_part(self):
        _, one = self.page()
        self.assertNotIn('class="toc"', one)
        (g,) = self.load(GUIDE + "\n## Turn it off\n\nFlip the switch.\n")
        self.assertIn('class="toc"', build.guide_page(g, {g["slug"]: g}))

    def test_page_closes_with_a_stuck_line_linking_discord(self):
        _, page = self.page()
        self.assertRegex(page, r'<p class="stuck"><strong>Stuck\?</strong>.*href="https://discord\.gg/')

    def test_guides_link_is_current_in_the_bar_on_guide_pages_only(self):
        _, page = self.page()
        self.assertIn('<a href="/guides/" aria-current="true">Guides</a>', page)
        learn = build.head("T", "D", "/learn/", {})
        self.assertIn('<a href="/guides/">Guides</a>', learn)

    def test_index_groups_guides_by_section_in_section_order(self):
        guides = self.load()
        page = build.guides_index_page(guides)
        self.assertIn('<a href="/guides/connect-a-thing/">Connect a thing to Mima</a>', page)
        self.assertIn(">AI agents</h2>", page)
        self.assertNotIn(">Settings</h2>", page)  # empty sections are left out

    def test_og_keys_cannot_collide_with_learn_slugs(self):
        self.assertEqual(build.og_key("/guides/"), "guides")
        self.assertEqual(build.og_key("/guides/connect-a-thing/"), "guide-connect-a-thing")
        self.assertEqual(build.og_key("/learn/connect-a-thing/"), "connect-a-thing")

    def test_sitemap_lists_guides_after_learn(self):
        (g,) = self.load()
        a = {"url": "/learn/one/", "updated_d": datetime.date(2026, 3, 1)}
        root = ET.fromstring(build.sitemap([{"url": "/learn/topics/t/", "articles": [a]}], [a], [g]))
        self.assertEqual([u.find("s:loc", NS).text for u in root.findall("s:url", NS)][-2:], [
            "https://www.mima.social/guides/", "https://www.mima.social/guides/connect-a-thing/"])

    def test_llms_section_is_replaced_in_place_and_stable(self):
        guides = self.load()
        text = "# Mima\n\n## Learn\n\nx\n\n## Optional\n\n- y\n"
        once = build.put_section(text, "Guides", build.llms_guides_section(guides))
        self.assertEqual(build.put_section(once, "Guides", build.llms_guides_section(guides)), once)
        self.assertLess(once.index("## Learn"), once.index("## Guides"))
        self.assertLess(once.index("## Guides"), once.index("## Optional"))
        self.assertIn("- [Connect a thing to Mima](https://www.mima.social/guides/connect-a-thing.md): "
                      "Connect a thing in two clicks. (Works with Mima 0.7.0.)", once)

    def test_related_guide_is_listed_and_an_unknown_slug_fails_the_build(self):
        (g,) = self.load(GUIDE.replace("app_version: 0.7.0", "app_version: 0.7.0\nrelated: other"))
        other = dict(g, slug="other", title="Other guide", url="/guides/other/", md_url="/guides/other.md", related=[])
        both = {g["slug"]: g, "other": other}
        self.assertIn('<li class="entry"><h3><a href="/guides/other/">Other guide</a></h3>'
                      '<p>Connect a thing in two clicks.</p><p class="meta">Guide</p></li>', build.guide_page(g, both))
        self.assertIn("## Related\n\n- [Other guide](https://www.mima.social/guides/other.md)", build.guide_md(g, both))
        with self.assertRaises(SystemExit) as stop:
            build.guide_page(g, {g["slug"]: g})
        self.assertIn("other", str(stop.exception))

    def test_index_markdown_lists_guides_under_their_sections(self):
        text = build.guides_index_md(self.load())
        self.assertIn("## AI agents\n\n- [Connect a thing to Mima](https://www.mima.social/guides/connect-a-thing.md): "
                      "Connect a thing in two clicks. (Works with Mima 0.7.0.)", text)

    def test_guide_markdown_copy_has_absolute_links_and_the_stuck_line(self):
        (g,) = self.load()
        text = build.guide_md(g, {g["slug"]: g})
        self.assertIn("![The Settings window](https://www.mima.social/site-assets/app/a.webp", text)
        self.assertIn("Stuck? Ask in the Mima Discord: https://discord.gg/", text)
        self.assertNotIn("<!-- include", text)



# ---------------------------------------------------------------- the download page (#81)

# Where _redirects sends /download/mima.dmg. This and that one line are the only
# places the file's host is written; the host may still change (desktop#2933).
DMG_TARGET = "https://downloads.mima.social/Mima-latest-arm64.dmg"
# No page may link the file's host directly, whichever host it is or was.
FILE_HOSTS = ("r2.dev", DMG_TARGET.split("/")[2])


class DownloadPage(unittest.TestCase):
    def setUp(self):
        build.SPRITE, build.WORDMARK = build.sprite(), build.wordmark()
        self.page = build.download_page()

    def test_it_is_kept_out_of_search_and_the_crawler_files(self):
        self.assertIn('<meta name="robots" content="noindex" />', self.page)
        self.assertNotIn('rel="canonical"', self.page)
        self.assertNotIn("/download", (_paths.ROOT / "sitemap.xml").read_text())
        topics = build.load_topics()
        articles = build.load_articles(topics)
        self.assertNotIn("/download", build.sitemap(topics, articles, build.load_guides()))

    def test_the_bar_has_no_download_pill_and_the_page_no_pink(self):
        bar = re.search(r'<header class="bar">(.*?)</header>', self.page, re.S).group(1)
        self.assertNotIn("data-download", bar)
        self.assertNotIn('class="pill"', bar)
        self.assertIn('<a href="/">Home</a>', bar)
        self.assertIn('<a href="/guides/">Guides</a>', bar)
        # No lime band either: its Download pill would offer what is already happening.
        self.assertNotIn('class="band"', self.page)
        self.assertNotIn("data-download", self.page)
        # Every other page keeps its pill.
        self.assertIn('class="pill"', build.head("T", "D", "/guides/", {}))

    def test_its_bar_and_footer_are_exactly_a_guides_pages(self):
        # Owner, 2026-12-11: no custom footer, logo or fonts. The page is built
        # with the same head() and foot() as Guides; the one difference is that
        # its bar has no Download pill.
        guide = (_paths.ROOT / "guides" / "find-your-way-around" / "index.html").read_text()

        def part(page, pattern):
            return re.search(pattern, page, re.S).group(0)

        pill = re.compile(r'\s*<a class="pill".*?</a>(?=\s*</div>\s*</header>)', re.S)
        current = re.compile(r' aria-current="[a-z]+"')
        bar = r'<header class="bar">.*?</header>'
        self.assertEqual(part(self.page, bar), current.sub("", pill.sub("", part(guide, bar))))
        self.assertIn('class="pill"', part(guide, bar))
        footer = r'<footer class="site">.*?</footer>'
        self.assertEqual(part(self.page, footer), part(guide, footer))
        for face in ("MimaDisplay-ExtraBold.subset.woff2", "MimaUI-Regular.subset.woff2", '<link rel="stylesheet" href="/learn/learn.css" />',
                     '<link rel="icon" type="image/svg+xml" href="/favicon.svg" />'):
            self.assertIn(face, self.page.split("</head>")[0])
            self.assertIn(face, guide.split("</head>")[0])
        self.assertNotIn("@font-face", (_paths.ROOT / "download" / "download.css").read_text())

    def test_the_step_pictures_use_real_art_with_its_provenance(self):
        import json
        folder = _paths.ROOT / "site-assets" / "download"
        for name in ("install-window.webp", "mima-icon.webp", "dmg-file-icon.webp", "applications-folder.webp"):
            self.assertIn(f"/site-assets/download/{name}", self.page + (_paths.ROOT / "download" / "download.css").read_text(), name)
            note = json.loads((folder / f"{name}.json").read_text())
            self.assertTrue(note["prompt"].startswith("Origin: "), name)
        # Apple's icons come only from the owner's own screenshots.
        for name in ("dmg-file-icon.webp", "applications-folder.webp"):
            note = json.loads((folder / f"{name}.json").read_text())
            self.assertIn("owner's own screenshot", note["prompt"])
            self.assertTrue(note["artwork"].startswith("Apple"))

    def test_the_install_steps_are_the_dmg_windows_own(self):
        # mima-social/desktop@v0.7.0 resources/dmg/generate-background.mjs draws
        # "Install Mima / Drag Mima into your Applications folder".
        steps = re.findall(r"<li>\s*<p>([^\n]*?)</p>", re.search(r'<ol class="install" role="list">(.*?)</ol>', self.page, re.S).group(1), re.S)
        self.assertEqual([re.sub(r"<[^>]+>", "", s) for s in steps], [
            "Open Mima-latest-arm64.dmg from your Downloads folder.",
            "Drag Mima into your Applications folder.",
            "Open Mima from Applications, then select Open.",
        ])
        # The pictures are decoration: the captions carry the steps.
        self.assertEqual(self.page.count('<div class="shot'), 3)
        for shot in re.findall(r'<div class="shot[^>]*>', self.page):
            self.assertIn('aria-hidden="true"', shot)
        for img in re.findall(r"<img [^>]*>", self.page):
            self.assertIn('alt=""', img)

    def test_the_file_link_is_the_one_redirect_and_nothing_points_at_r2(self):
        for host in FILE_HOSTS:
            self.assertNotIn(host, self.page)
        self.assertGreaterEqual(self.page.count('href="/download/mima.dmg" data-retry'), 2)
        noscript = re.search(r"<noscript>(.*?)</noscript>", self.page, re.S).group(1)
        self.assertIn('href="/download/mima.dmg"', noscript)
        rules = [line.split() for line in (_paths.ROOT / "_redirects").read_text().splitlines()
                 if line.strip() and not line.startswith("#")]
        dmg = [r for r in rules if r[0] == "/download/mima.dmg"]
        self.assertEqual(dmg, [["/download/mima.dmg",
                                DMG_TARGET, "302"]])
        # Owner, 2026-12-14 (mima-social/desktop#2933): the bucket's custom
        # domain, not Cloudflare's shared r2.dev one, which some networks block.
        self.assertNotIn("r2.dev", "".join(r[1] for r in rules if len(r) > 1))
        # /download itself is the page now: a rewrite to it (a 200), never a redirect away.
        self.assertEqual([r for r in rules if r[0] in ("/download", "/download/")],
                         [["/download", "/download/index.html", "200!"]])

    def test_the_status_chip_is_a_live_region_that_starts_empty(self):
        self.assertRegex(self.page, r'<p class="dl-status" role="status"><span class="dl-chip" id="dl-chip" hidden>')

    def test_the_way_to_download_again_sits_right_under_the_chip(self):
        # Owner, 2026-12-14: the page can't know a background download worked,
        # so "Didn't start?" and the retry link are next to the chip, where a
        # failed download can never contradict the page.
        block = re.search(r'<div class="dl-started for-mac">(.*?)</div>', self.page, re.S).group(1)
        self.assertRegex(block, r'(?s)role="status".*</p>\s*<p class="dl-retry">Didn\'t start\? '
                                r'<a href="/download/mima\.dmg" data-retry>Download Mima again</a>\.</p>\s*$')
        self.assertNotIn("Download started", self.page)
        self.assertNotIn("If the download didn't start", self.page)
        self.assertIn('<span id="dl-chip-text"></span>', self.page)

    def test_as_written_it_thanks_nobody_for_a_download_that_has_not_started(self):
        # Without JavaScript nothing starts, so the title and the first
        # headline offer the download; download.js swaps in the thanks.
        self.assertIn("<title>Download Mima</title>", self.page)
        self.assertIn('<h1><span class="for-nojs">Download Mima for Mac</span>', self.page)
        # <noscript> shows nothing when scripts are on but download.js failed to
        # load, so the page as written links the file outside it too.
        outside = re.sub(r"<noscript>.*?</noscript>", "", self.page, flags=re.S)
        self.assertIn('<p class="lede for-nojs"><a href="/download/mima.dmg">Download Mima</a>', outside)

    def test_its_scripts_load_before_the_page_paints_and_the_build_writes_it(self):
        head = self.page.split("</head>")[0]
        self.assertIn('<script src="/track.js"></script>\n    <script src="/download/download.js"></script>', head)
        self.assertIn('<link rel="stylesheet" href="/download/download.css" />', head)
        self.assertEqual((_paths.ROOT / "download" / "index.html").read_text(), self.page)

    def test_the_updates_tick_is_double_opt_in(self):
        # As in #23: the tick goes to the Loops signup form from the browser,
        # and the page says a second email needs confirming.
        self.assertIn('<span id="dl-confirm" hidden> To get updates, confirm your subscription in the second email.</span>', self.page)
        script = (_paths.ROOT / "download" / "download.js").read_text()
        self.assertNotIn("updates: updates.checked", script)
        self.assertNotRegex(script, r"JSON\.stringify\(\{[^}]*updates")

    def test_the_headers_file_marks_the_page_noindex(self):
        text = (_paths.ROOT / "_headers").read_text()
        for path in ("/download", "/download/"):
            self.assertRegex(text, rf"(?m)^{path}\n  X-Robots-Tag: noindex$")


class DownloadPlacements(unittest.TestCase):
    """#81: every Download button says where it is, so /download can count
    downloads by placement. The file's host stays out of every page."""
    PLACES = {"hero", "closing_band", "learn_bar", "learn_band", "learn_try", "learn_margin"}

    def pages(self):
        yield _paths.ROOT / "index.html"
        for folder in ("learn", "guides"):
            yield from sorted((_paths.ROOT / folder).rglob("*.html"))

    def test_every_download_button_names_its_placement(self):
        seen = set()
        for path in self.pages():
            links = re.findall(r'<a [^>]*data-download[^>]*>', path.read_text())
            self.assertTrue(links, f"{path} has a Download button")
            for link in links:
                m = re.search(r'href="https://www\.mima\.social/download\?from=([a-z_]+)"', link)
                self.assertIsNotNone(m, f"{path}: {link}")
                self.assertIn(m.group(1), self.PLACES, str(path))
                seen.add(m.group(1))
        self.assertEqual(seen, self.PLACES)

    def test_the_landing_page_names_each_button_once(self):
        page = (_paths.ROOT / "index.html").read_text()
        self.assertEqual(re.findall(r'download\?from=([a-z_]+)" data-download', page), ["hero", "closing_band"])

    def test_no_page_links_the_r2_host(self):
        for path in list(self.pages()) + [_paths.ROOT / "llms.txt", _paths.ROOT / "download" / "index.html"]:
            for host in FILE_HOSTS:
                self.assertNotIn(host, path.read_text(), f"{path}: {host}")

    def test_learn_and_guides_load_the_shared_tracker_and_download_does_not_load_it_twice(self):
        self.assertIn('<script src="/track.js" defer></script>', build.foot())
        build.SPRITE, build.WORDMARK = build.sprite(), build.wordmark()
        self.assertEqual(build.download_page().count("/track.js"), 1)

    def test_the_guide_and_the_email_say_where_they_came_from(self):
        guide = (_paths.ROOT / "guides-src" / "guides" / "install-and-connect.md").read_text()
        self.assertIn("(https://www.mima.social/download?from=guide)", guide)
        mailer = (_paths.ROOT / "netlify" / "functions" / "email-download.mjs").read_text()
        self.assertIn('const DOWNLOAD_URL = "https://www.mima.social/download?from=email";', mailer)


# ---------------------------------------------------------------- what's public (#63)

import urllib.robotparser  # noqa: E402

ROOT = pathlib.Path(build.ROOT)
INTERNAL_URLS = [
    "/app-shots/board.html", "/app-shots/README.md", "/learn-src/build.py",
    "/guides-src/guides/install-and-connect.md", "/content/partials/connect-agent-howto.md",
    "/tools/submit_pages.py", "/tests/test_build.py", "/netlify/functions/email-download.mjs",
    "/README.md", "/PRODUCT.md", "/DESIGN.md",
]
# Folders that open PRs add (#87 emails/, #90 legal-src/, #47 labs-src/): blocked
# before they land, so there is no file to name yet. Move a path to INTERNAL_URLS
# when one exists.
COMING_INTERNAL_URLS = ["/emails/any-template.mjml", "/emails/", "/legal-src/any-page.md",
                        "/labs-src/labs.py", "/labs-src/posts/any-post.md", "/labs-src/"]
PUBLIC_URLS = [
    "/", "/learn/", "/learn/index.md", "/learn/topics/posting/", "/guides/", "/guides/index.md",
    "/site-assets/app/board.webp", "/llms.txt", "/sitemap.xml", "/launch.css", "/download",
    "/oauth/bluesky/client-metadata.json",
]


# Pages that may be in the sitemap: the home page, Learn, Guides, Labs posts
# (#47; never its drafts at /labs/drafts/) and the legal pages (#90). Every other
# path stays out, even a real page: /download is noindex, for one.
SITEMAP_SECTIONS = ("/learn/", "/guides/", "/labs/")
SITEMAP_PAGES = ("/", "/privacy/", "/terms/")
NEVER_IN_SITEMAP = ("/labs/drafts/",)


def sitemap_path_ok(path):
    """True if `path` may be listed in sitemap.xml at all."""
    if not path.endswith("/") or path.startswith(NEVER_IN_SITEMAP):
        return False
    return path in SITEMAP_PAGES or path.startswith(SITEMAP_SECTIONS)


class SitemapRule(unittest.TestCase):
    """The rule for sitemap paths, including the pages open PRs add."""

    def test_allows_public_pages_and_those_open_prs_add(self):
        for path in ("/", "/learn/", "/learn/topics/posting/", "/guides/install-and-connect/",
                     "/privacy/", "/terms/", "/labs/", "/labs/some-post/"):
            with self.subTest(path=path):
                self.assertTrue(sitemap_path_ok(path))

    def test_rejects_drafts_internals_and_other_files(self):
        for path in ("/labs/drafts/", "/labs/drafts/some-post/", "/labs-src/posts/x/",
                     "/labs/some-post.md", "/app-shots/board.html", "/app-shots/", "/privacy.md",
                     "/terms.md", "/download", "/download/", "/emails/", "/legal-src/",
                     "/content/partials/", "/README.md", "/privacy/old/", "/sitemap.xml"):
            with self.subTest(path=path):
                self.assertFalse(sitemap_path_ok(path))


class RealSitemap(unittest.TestCase):
    """The generated sitemap.xml, as committed and served, lists real public pages only."""

    @classmethod
    def setUpClass(cls):
        root = ET.fromstring((ROOT / "sitemap.xml").read_text())
        cls.locs = [u.find("s:loc", NS).text for u in root.findall("s:url", NS)]

    def test_every_url_is_a_real_public_page(self):
        self.assertGreater(len(self.locs), 3)
        robots = urllib.robotparser.RobotFileParser()
        robots.parse(build.ROBOTS.splitlines())
        for loc in self.locs:
            with self.subTest(loc=loc):
                self.assertTrue(loc.startswith(build.SITE + "/"), "not on the site")
                path = loc[len(build.SITE):]
                self.assertTrue(sitemap_path_ok(path), "not a page the sitemap may list")
                self.assertFalse(Internals.covered(path), "a path _redirects hides")
                self.assertTrue(robots.can_fetch("*", loc), "robots.txt disallows it")
                page = ROOT / path.strip("/") / "index.html"
                self.assertTrue(page.is_file(), "no generated index.html")
                html = page.read_text()
                self.assertNotRegex(html, r'<meta name="robots" content="[^"]*noindex', "page is noindex")
                self.assertIn(f'<link rel="canonical" href="{loc}" />', html, "canonical is elsewhere")

    def test_no_url_is_listed_twice(self):
        self.assertEqual(len(self.locs), len(set(self.locs)))


class Internals(unittest.TestCase):
    """Repo internals are blocked for crawlers and 404 in production."""

    def robots(self):
        parser = urllib.robotparser.RobotFileParser()
        parser.parse(build.ROBOTS.splitlines())
        return parser

    def test_robots_disallows_internal_paths(self):
        robots = self.robots()
        for path in INTERNAL_URLS + COMING_INTERNAL_URLS:
            with self.subTest(path=path):
                self.assertFalse(robots.can_fetch("*", build.SITE + path))

    def test_robots_still_allows_public_pages(self):
        robots = self.robots()
        for path in PUBLIC_URLS:
            with self.subTest(path=path):
                self.assertTrue(robots.can_fetch("*", build.SITE + path))

    def test_robots_file_matches_the_source(self):
        self.assertEqual((ROOT / "robots.txt").read_text(), build.ROBOTS)

    def test_redirects_force_a_404_for_every_internal_path(self):
        rules = [line.split() for line in (ROOT / "_redirects").read_text().splitlines()
                 if line.strip() and not line.startswith("#")]
        forced = {r[0] for r in rules if r[-1] == "404!"}
        self.assertEqual(forced, set(build.INTERNAL))

    @staticmethod
    def covered(path):
        return any(path == rule or (rule.endswith("/*") and path.startswith(rule[:-1])) for rule in build.INTERNAL)

    def test_sample_internal_files_exist_and_are_covered(self):
        for path in INTERNAL_URLS:
            with self.subTest(path=path):
                self.assertTrue((ROOT / path.lstrip("/")).is_file(), "test names a file that is gone")
                self.assertTrue(self.covered(path))
        for path in COMING_INTERNAL_URLS:
            with self.subTest(path=path):
                self.assertTrue(self.covered(path))
