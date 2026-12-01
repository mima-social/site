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

