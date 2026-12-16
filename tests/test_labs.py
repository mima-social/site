"""Unit tests for labs-src/labs.py, the Labs (blog) build, and for the hooks
it uses in learn-src/build.py and md.py."""

import datetime
import json
import re
import unittest
import xml.etree.ElementTree as ET

import _paths
import build
import labs
import md

ROOT = _paths.ROOT
ATOM = {"a": "http://www.w3.org/2005/Atom"}
AUTHORS = {
    "ada": {"id": "ada", "name": "Ada Example", "role": "Engineer", "url": "https://ada.example/", "photo": "/site-assets/authors/ada.webp"},
    "bo": {"id": "bo", "name": "Bo", "role": "Designer", "url": "", "photo": ""},
}
CATEGORIES = {"Engineering": {"name": "Engineering", "slug": "engineering"}}


def post(slug="one", extra="", body="Hello.\n", author="ada"):
    source = (f"---\ntitle: Post {slug}\nslug: {slug}\ndeck: About {slug} & more.\ncategory: Engineering\n"
              f"date: 2026-03-01\nauthor: {author}\n{extra}---\n\n{body}")
    return labs.load_post(source, f"{slug}.md", AUTHORS, CATEGORIES)


class ImageSize(unittest.TestCase):
    def test_webp_png_and_jpeg(self):
        self.assertEqual(labs.image_size(ROOT / "site-assets/app/board.webp"), (1920, 1296))
        self.assertEqual(labs.image_size(ROOT / "site-assets/Logo.png"), (834, 550))
        self.assertEqual(labs.image_size(ROOT / "site-assets/og/learn.jpg"), (2400, 1260))

    def test_other_files_are_refused(self):
        with self.assertRaises(ValueError):
            labs.image_size(ROOT / "robots.txt")


class Callouts(unittest.TestCase):
    def test_parse(self):
        self.assertEqual(labs.parse_callout("44 13 from 30.5 0 | Network filters"),
                         {"to": (44.0, 13.0), "from": (30.5, 0.0), "text": "Network filters"})

    def test_bad_shapes(self):
        for text in ("44 13 | No disc", "44 13 from 30 0", "144 13 from 30 0 | Off the figure"):
            with self.assertRaises(ValueError):
                labs.parse_callout(text)

    def test_path_runs_from_disc_to_target(self):
        d = labs.callout_path((0, 0), (100, 0))
        self.assertTrue(d.startswith("M0.0 0.0 C "))
        self.assertTrue(d.endswith(", 100.0 0.0"))
        # The two control points sit on opposite sides of the line: an S-curve.
        ys = [float(n) for n in re.findall(r"-?\d+\.\d", d)][3::2][:2]
        self.assertLess(ys[0] * ys[1], 0)

    def test_zero_length_path_does_not_divide_by_zero(self):
        self.assertTrue(labs.callout_path((5, 5), (5, 5)).startswith("M5.0 5.0"))


class SmallHelpers(unittest.TestCase):
    def test_initials(self):
        self.assertEqual(labs.initials("Dave Monk"), "DM")
        self.assertEqual(labs.initials("Rachel Lee Nabors"), "RN")
        self.assertEqual(labs.initials("mima"), "M")

    def test_host(self):
        self.assertEqual(labs.host("https://www.mima.social/"), "mima.social")
        self.assertEqual(labs.host("http://a.example/b/"), "a.example/b")

    def test_title_class(self):
        self.assertEqual(labs.title_class("Short title"), "")
        self.assertEqual(labs.title_class("x" * 41), "long")


class Margin(unittest.TestCase):
    def test_split_notes(self):
        body, notes, numbers = labs.split_notes(
            "Text[^a].\n\n::: number 68ch | wide | lime\n\n```\n[^a]: in code\n::: number 1 | x\n```\n\n[^a]: The *note*.\n")
        self.assertEqual(notes, {"a": "The *note*."})
        self.assertEqual(numbers, [{"figure": "68ch", "label": "wide", "flags": ["lime"]}])
        self.assertIn("<!--number:0-->", body)
        self.assertIn("[^a]: in code\n::: number 1 | x", body)  # fenced code is left alone

    def test_number_needs_a_label(self):
        with self.assertRaises(ValueError):
            labs.split_notes("::: number 68ch\n")

    def render(self, source):
        body, notes, numbers = labs.split_notes(source)
        blocks, _ = md.to_blocks(body)
        return labs.with_margin(blocks, notes, numbers)

    def test_notes_are_numbered_in_reading_order_and_follow_their_block(self):
        out, count = self.render("One[^z].\n\nTwo.\n\nThree[^a] and `[^a]`.\n\n[^a]: Later.\n[^z]: First.\n")
        self.assertEqual(count, 2)
        blocks = out.split("\n")
        self.assertIn('<a id="snr-1" href="#sn-1" aria-label="Note 1">1</a>', blocks[0])
        # The aside comes right after its paragraph and covers rows 1 to 3 (the next aside's row).
        self.assertTrue(blocks[1].startswith('<aside class="margin-notes first" style="--r:1;--e:3">'))
        self.assertIn(">First.</span>", blocks[1])
        self.assertEqual(blocks[2], "<p>Two.</p>")
        self.assertIn("<code>[^a]</code>", blocks[3])  # inline code keeps its text
        self.assertTrue(blocks[4].startswith('<aside class="margin-notes" style="--r:3;--e:4">'))

    def test_number_card_hangs_on_the_block_before_it(self):
        out, count = self.render("## Head\n\nPara.\n\n::: number 9 | things | illustrative\n")
        self.assertEqual(count, 0)
        self.assertIn('<aside class="margin-notes tight" style="--r:2;--e:3"><p class="bignum"><b>9</b>'
                      '<span>things</span><span class="tag">Illustrative</span></p></aside>', out)

    def test_uncited_and_unknown_notes(self):
        with self.assertRaises(ValueError):
            self.render("Text.\n\n[^a]: Never cited.\n")
        out, _ = self.render("A regex [^b] stays.\n")
        self.assertEqual(out, "<p>A regex [^b] stays.</p>")

    def test_code_blocks_are_not_scanned(self):
        out, count = self.render("Cite[^a].\n\n```\nre.sub('[^a]', '')\n```\n\n[^a]: Note.\n")
        self.assertEqual(count, 1)
        self.assertIn("re.sub(&#x27;[^a]&#x27;", out)

    def test_plain_markdown(self):
        text = labs.plain_markdown("See [x](/learn/).\n\n::: number 9 | things | illustrative\n\n```\n::: number 1 | x\n```\n")
        self.assertIn("See [x](https://www.mima.social/learn/).", text)
        self.assertIn("> **9**: things (illustrative)", text)
        self.assertIn("```\n::: number 1 | x\n```", text)


class ToBlocks(unittest.TestCase):
    def test_to_html_is_the_blocks_joined(self):
        source = "## A\n\nText.\n\n- one\n- two\n"
        blocks, headings = md.to_blocks(source)
        self.assertEqual(len(blocks), 3)
        self.assertEqual(md.to_html(source), ("\n".join(blocks), headings))


class LoadPost(unittest.TestCase):
    def test_published_and_draft_paths(self):
        self.assertEqual(post()["url"], "/labs/one/")
        draft = post(extra="draft: true\ncompact: true\n")
        self.assertEqual((draft["url"], draft["md_url"]), ("/labs/drafts/one/", "/labs/drafts/one.md"))
        self.assertTrue(draft["compact"])

    def test_missing_or_unknown_fields(self):
        for source in ("---\ntitle: T\n---\n", ):
            with self.assertRaises(ValueError):
                labs.load_post(source, "x.md", AUTHORS, CATEGORIES)
        with self.assertRaises(ValueError):
            post(author="nobody")
        with self.assertRaises(ValueError):
            post(extra="figure: /site-assets/app/board.webp\n")  # no alt text
        with self.assertRaises(ValueError):
            post(extra="callout-1: 1 1 from 2 2 | Needs a figure and two more\n")

    def test_needed_markers_are_for_drafts_only(self):
        fields = "deck: [NEEDED: deck]\n"
        source = ("---\ntitle: T\nslug: t\n" + fields + "category: [NEEDED: category]\ndate: 2026-03-01\n"
                  "author: ada\n{}---\n\nBody.\n")
        draft = labs.load_post(source.format("draft: true\n"), "t.md", AUTHORS, CATEGORIES)
        self.assertEqual(draft["category"], "[NEEDED: category]")
        self.assertIn("[NEEDED: deck]", labs.post_page(draft, []))
        with self.assertRaises(ValueError):
            labs.load_post(source.format(""), "t.md", AUTHORS, CATEGORIES)
        with self.assertRaises(ValueError):  # in the body
            post(body="Text [NEEDED: a number].\n")
        with self.assertRaises(ValueError):  # on the author
            labs.load_post("---\ntitle: T\nslug: t\ndeck: D\ncategory: Engineering\ndate: 2026-03-01\nauthor: x\n---\n\nB\n",
                           "t.md", {"x": {"id": "x", "name": "X", "role": "[NEEDED: role]", "url": "", "photo": ""}}, CATEGORIES)
        with self.assertRaises(ValueError):  # a draft still needs a real category or a marker
            labs.load_post(source.format("draft: true\n").replace("[NEEDED: category]", "Nonsense"), "t.md", AUTHORS, CATEGORIES)

    def test_figure_and_callouts(self):
        p = post(extra="figure: /site-assets/app/board.webp\nfigure-alt: The \"wall\"\n"
                       + "".join(f"callout-{i}: {i}0 10 from {i}0 0 | Label {i}\n" for i in (1, 2, 3)))
        self.assertEqual(p["figure_size"], (1920, 1296))
        fig = labs.hero_figure(p)
        self.assertIn('alt="The &quot;wall&quot;" width="1920" height="1296"', fig)
        self.assertEqual(fig.count('<path d="M'), 3)
        self.assertIn('viewBox="0 0 1000 675"', fig)
        self.assertIn("<li>Label 3</li>", fig)
        self.assertNotIn("<path", labs.hero_figure(p, callouts=False))


class Credits(unittest.TestCase):
    def test_author_with_link_and_photo(self):
        html = labs.credits(post(extra="shipped: A thing\n"))
        self.assertIn('<a href="https://ada.example/" rel="author">ada.example</a>', html)
        self.assertIn('<img class="face" src="/site-assets/authors/ada.webp" alt="" width="64" height="64"', html)
        self.assertIn("<dt>What shipped</dt><dd>A thing</dd>", html)
        self.assertEqual(re.findall(r"<dt>(.*?)</dt>", html), ["Role", "What shipped", "Read"])
        self.assertIn('<dd>1 min<span class="dot"> · </span><time datetime="2026-03-01">1 Mar 2026</time></dd>', html)

    def test_author_without_link_or_photo_gets_neither(self):
        html = labs.credits(post(author="bo"))
        self.assertNotIn("<a ", html)
        self.assertNotIn("<img", html)
        self.assertIn('<span class="face" aria-hidden="true" style="--s:64px">B</span>', html)
        self.assertNotIn("What shipped", html)

    def test_person_json_ld_leaves_out_what_is_missing(self):
        self.assertEqual(labs.person_ld(AUTHORS["bo"]), {"@type": "Person", "name": "Bo", "jobTitle": "Designer"})
        self.assertEqual(labs.person_ld(AUTHORS["ada"]), {
            "@type": "Person", "name": "Ada Example", "jobTitle": "Engineer", "url": "https://ada.example/",
            "image": "https://www.mima.social/site-assets/authors/ada.webp"})


class Outputs(unittest.TestCase):
    """The feed, sitemap rows and llms.txt section carry published posts only."""

    def setUp(self):
        self.live = post("live", body="Body <b>&</b> [link](/learn/).\n")
        self.draft = post("hidden", extra="draft: true\n")
        self.posts = [self.live, self.draft]

    def test_feed_is_valid_atom_without_drafts(self):
        root = ET.fromstring(labs.feed(self.posts))
        self.assertEqual(root.tag, "{http://www.w3.org/2005/Atom}feed")
        for required in ("a:title", "a:id", "a:updated"):
            self.assertIsNotNone(root.find(required, ATOM))
        self.assertEqual(root.find("a:updated", ATOM).text, "2026-03-01T00:00:00Z")
        entries = root.findall("a:entry", ATOM)
        self.assertEqual(len(entries), 1)
        e = entries[0]
        self.assertEqual(e.find("a:id", ATOM).text, "https://www.mima.social/labs/live/")
        self.assertEqual(e.find("a:title", ATOM).text, "Post live")
        self.assertEqual(e.find("a:summary", ATOM).text, "About live & more.")
        self.assertEqual(e.find("a:author/a:uri", ATOM).text, "https://ada.example/")
        self.assertIn('href="https://www.mima.social/learn/"', e.find("a:content", ATOM).text)
        self.assertNotIn("hidden", labs.feed(self.posts))

    def test_empty_feed_is_still_valid_and_the_same_every_run(self):
        xml = labs.feed([self.draft])
        root = ET.fromstring(xml)
        self.assertEqual(root.findall("a:entry", ATOM), [])
        self.assertEqual(root.find("a:updated", ATOM).text, "2026-11-23T00:00:00Z")
        self.assertEqual(xml, labs.feed([self.draft]))

    def test_sitemap_rows(self):
        self.assertEqual(labs.sitemap_rows(self.posts), [("/labs/", datetime.date(2026, 3, 1)),
                                                         ("/labs/live/", datetime.date(2026, 3, 1))])
        self.assertEqual(labs.sitemap_rows([self.draft]), [])

    def test_llms_section(self):
        section = labs.llms_section(self.posts)
        self.assertTrue(section.startswith("## Labs\n"))
        self.assertIn("- [Post live](https://www.mima.social/labs/live.md): About live & more.", section)
        self.assertNotIn("hidden", section)
        self.assertEqual(labs.llms_section([self.draft]), "")

    def test_markdown_twin(self):
        text = labs.post_md(self.live)
        self.assertTrue(text.startswith("# Post live\n\n> About live & more.\n"))
        self.assertIn("By [Ada Example](https://ada.example/), Engineer", text)
        self.assertNotIn("Draft.", text)
        self.assertIn("Draft. ", labs.post_md(self.draft))


class Pages(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        build.SPRITE, build.WORDMARK = build.sprite(), build.wordmark()

    def ld(self, page):
        blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', page, re.S)
        self.assertEqual(len(blocks), 1)
        return json.loads(blocks[0])["@graph"]

    def test_post_page(self):
        p = post(extra="figure: /site-assets/app/board.webp\nfigure-alt: Wall\n")
        page = labs.post_page(p, [])
        posting = next(x for x in self.ld(page) if x["@type"] == "BlogPosting")
        self.assertEqual(posting["author"]["@type"], "Person")
        self.assertEqual(posting["headline"], "Post one")
        self.assertEqual(posting["image"], "https://www.mima.social/site-assets/app/board.webp")
        self.assertIn('<a href="/labs/" aria-current="true">Labs</a>', page)
        self.assertIn('<a href="/learn/">Learn</a>', page)
        self.assertIn('type="application/atom+xml" href="https://www.mima.social/labs/feed.xml"', page)
        self.assertIn('<meta property="og:type" content="article" />', page)
        self.assertNotIn("noindex", page)
        self.assertNotIn("draft-note", page)

    def test_draft_page_is_marked_and_noindex(self):
        page = labs.post_page(post(extra="draft: true\n"), [])
        self.assertIn('<meta name="robots" content="noindex" />', page)
        self.assertIn('<p class="draft-note"><strong>Draft.</strong>', page)

    def test_labs_css_loads_after_learn_css(self):
        page = labs.post_page(post(), [])
        self.assertLess(page.index("/learn/learn.css"), page.index("/labs/labs.css"))

    def test_index_lists_published_posts_only_in_its_data(self):
        a, b = post("a"), post("b", extra="draft: true\n")
        page = labs.index_page([a, b], drafts=True)
        blog = next(x for x in self.ld(page) if x["@type"] == "Blog")
        self.assertEqual([x["headline"] for x in blog["blogPost"]], ["Post a"])
        self.assertIn("noindex", page)
        self.assertIn('<span class="tag">Draft</span>', page)

    def test_empty_index_is_noindex_and_says_so(self):
        page = labs.index_page([])
        self.assertIn("noindex", page)
        self.assertIn("Nothing is published yet.", page)
        self.assertIn('<a href="/labs/" aria-current="page">Labs</a>', page)


class StrictFlags(unittest.TestCase):
    """Review round 2, finding 1: a mistyped `draft:` value used to publish the post."""

    def test_draft_is_only_true_or_false(self):
        self.assertTrue(post(extra="draft: true\n")["draft"])
        self.assertFalse(post(extra="draft: false\n")["draft"])
        self.assertFalse(post()["draft"])  # no `draft:` line: published

    def test_any_other_draft_value_fails_with_the_file_name(self):
        for value in ("true # optional", "ture", "yes", "True", "1", "", "on"):
            with self.subTest(value=value):
                with self.assertRaises(ValueError) as caught:
                    post("bad", extra=f"draft: {value}\n")
                self.assertTrue(str(caught.exception).startswith("bad.md: "), str(caught.exception))
                self.assertIn("draft", str(caught.exception))

    def test_compact_is_strict_too(self):
        self.assertTrue(post(extra="compact: true\n")["compact"])
        self.assertFalse(post(extra="compact: false\n")["compact"])
        with self.assertRaises(ValueError):
            post(extra="compact: true # optional\n")

    def test_a_mistyped_key_fails_instead_of_publishing(self):
        for line in ("drafts: true\n", "Draft: true\n", "dratf: true\n"):
            with self.subTest(line=line):
                with self.assertRaises(ValueError) as caught:
                    post("typo", extra=line)
                self.assertTrue(str(caught.exception).startswith("typo.md: "))

    def test_a_compact_post_with_a_readme_style_comment_does_not_publish(self):
        # The reviewer's reproduction: a compact post whose `draft:` line is
        # written the README way, with an inline comment.
        source = ("---\ntitle: Short\nslug: short\ndeck: D\ncategory: Engineering\ndate: 2026-11-22\n"
                  "author: ada\ndraft: true # optional\ncompact: true\n---\n\nA short post.\n")
        with self.assertRaises(ValueError) as caught:
            labs.load_post(source, "short.md", AUTHORS, CATEGORIES)
        self.assertIn("short.md: `draft` must be `true` or `false`", str(caught.exception))

    def test_a_front_matter_line_without_a_colon_fails(self):
        # `draft true` was skipped as if it were not there: the post published.
        for line in ("draft true\n", "draft = true\n"):
            with self.subTest(line=line):
                with self.assertRaises(ValueError) as caught:
                    post("nocolon", extra=line)
                self.assertTrue(str(caught.exception).startswith("nocolon.md: "))
        self.assertTrue(post(extra="# a comment line\ndraft: true\n\n")["draft"])  # whole-line comments and blanks are fine

    def test_the_readme_front_matter_example_loads_as_a_draft(self):
        readme = (ROOT / "README.md").read_text()
        section = readme[readme.index("## Labs"):]
        example = re.search(r"```\n(---\n.*?\n---)\n```", section, re.S).group(1)
        p = labs.load_post(example + "\n\nBody.\n", "README.md", labs.load_authors(), labs.load_categories())
        self.assertTrue(p["draft"])
        self.assertTrue(p["compact"])


def netlify_rules():
    """Path patterns the site 404s (forced `404!` in _redirects) and noindexes
    (`X-Robots-Tag: noindex` in _headers), as regexes."""
    def rx(pattern):
        return re.compile("^" + re.escape(pattern).replace(r"\*", ".*") + "$")
    gone = [rx(line.split()[0]) for line in (ROOT / "_redirects").read_text().splitlines()
            if line.strip() and not line.startswith("#") and line.split()[-1] == "404!"]
    noindex, path = [], None
    for line in (ROOT / "_headers").read_text().splitlines():
        if line.startswith("/"):
            path = line.strip()
        elif line.strip() == "X-Robots-Tag: noindex" and path:
            noindex.append(rx(path))
    return gone, noindex


class DraftsStayOutOfProduction(unittest.TestCase):
    """Review round 2, finding 2. The site publishes the repository root, so
    every file that carries a draft is either 404 (its source) or noindex (its
    built pages and share images, which deploy previews show), and no public
    list (sitemap, feed, llms.txt, /labs/) names one."""

    @classmethod
    def setUpClass(cls):
        cls.drafts = [p for p in labs.load_posts() if p["draft"]]
        cls.marks = [m for p in cls.drafts for m in (p["slug"], p["title"])]

    def test_no_public_list_names_a_draft(self):
        for name in ("sitemap.xml", "llms.txt", "labs/feed.xml", "labs/index.html"):
            text = (ROOT / name).read_text()
            self.assertNotIn("/labs/drafts/", text, name)
            for mark in self.marks:
                self.assertNotIn(mark, text, name)

    def test_every_served_file_with_a_draft_in_it_is_404_or_noindex(self):
        import subprocess
        gone, noindex = netlify_rules()
        files = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split()
        found = []
        for name in files:
            if any(part.startswith(".") for part in name.split("/")):
                continue  # Netlify does not serve dot folders (/.impeccable/… is 404)
            path = ROOT / name
            if not path.is_file():
                continue
            text = path.read_bytes().decode("utf-8", "ignore")
            if not any(m in name or m in text for m in self.marks):
                continue
            found.append(name)
            url = "/" + name
            if any(r.match(url) for r in gone):
                continue
            self.assertTrue(any(r.match(url) for r in noindex) and not name.startswith("labs-src/"),
                            f"{url} carries a draft but is neither 404 nor noindex in production")
        self.assertTrue(any(n.startswith("labs-src/posts/") for n in found) or not self.drafts)

    def test_post_sources_are_404(self):
        gone, _ = netlify_rules()
        for url in ("/labs-src/posts/2026-01-01-any.md", "/labs-src/authors.json"):
            self.assertTrue(any(r.match(url) for r in gone), url)


class NarrowBar(unittest.TestCase):
    """Review round 2, finding 3. At 320px the Download pill ran to x=332 on
    every page with the shared bar. CI has no browser, so this checks the rule
    that fixes it is in learn.css; the widths were measured in Chrome (see the
    PR body)."""

    def test_a_320px_bar_tightens_the_gaps_wordmark_and_pill(self):
        css = (ROOT / "learn/learn.css").read_text()
        self.assertRegex(css, r"@media \(max-width: 359px\)")
        narrow = re.search(r"@media \(max-width: 359px\) \{(.*?)\n\}", css, re.S).group(1)
        for selector in (".bar-row", ".wordmark", ".bar-nav a", ".pill"):
            self.assertIn(selector + " {", narrow, selector)


    def block(self, width):
        css = (ROOT / "learn/learn.css").read_text()
        return re.search(rf"@media \(max-width: {width}px\) \{{(.*?)\n\}}", css, re.S).group(1)

    def test_the_320px_wordmark_leaves_the_pill_inside_the_gutter(self):
        # At 70px the pill still ended 6px into the 20px gutter at 320px.
        width = int(re.search(r"\.wordmark \{ width: (\d+)px; \}", self.block(359)).group(1))
        self.assertLessEqual(width, 64)

    def test_a_599px_step_keeps_the_download_pill_on_one_line(self):
        # With Home, Labs and Guides in the bar, "Download for Mac" wrapped to
        # two lines from 561px to 594px. The step must come before the 560px
        # one, which overrides it on phones.
        css = (ROOT / "learn/learn.css").read_text()
        narrow = self.block(599)
        self.assertIn(".bar-nav a {", narrow)
        self.assertIn(".bar-row {", narrow)
        self.assertLess(css.index("@media (max-width: 599px)"), css.index("@media (max-width: 560px)"))


class ClosingBand(unittest.TestCase):
    """Review round 2, finding 4: axe's `region` rule flagged the closing
    download band (outside <main> and <footer>) on every Learn, Guides and
    Labs page. It is now a region named by its heading."""

    def test_band_is_a_named_region(self):
        band = build.band()
        self.assertTrue(band.startswith('<section class="band" aria-labelledby="band-title">'), band[:80])
        self.assertIn('<h2 id="band-title">', band)
        self.assertTrue(band.rstrip().endswith("</section>"))

    def test_built_pages_carry_it_once(self):
        for name in ("learn/index.html", "guides/index.html", "labs/index.html"):
            page = (ROOT / name).read_text()
            self.assertEqual(page.count('id="band-title"'), 1, name)
            self.assertNotIn('<div class="band">', page, name)


class PreviewCoverage(unittest.TestCase):
    """Review round 2, finding 5 (#44): the built pages, which the deploy
    preview serves, show the empty state, the compact sleeve without a
    `shipped` cell, callouts and sidenotes."""

    @classmethod
    def setUpClass(cls):
        cls.posts = labs.load_posts()

    def page(self, p):
        return (ROOT / p["url"].lstrip("/") / "index.html").read_text()

    def test_labs_index_shows_the_empty_state_while_nothing_is_published(self):
        page = (ROOT / "labs/index.html").read_text()
        if labs.published(self.posts):
            self.assertNotIn('<p class="empty">', page)
        else:
            self.assertIn('<p class="empty">Nothing is published yet.', page)
            self.assertIn('class="post index is-empty"', page)
            self.assertIn('<meta name="robots" content="noindex" />', page)

    def test_every_built_post_shows_its_own_features(self):
        for p in self.posts:
            with self.subTest(slug=p["slug"]):
                page = self.page(p)
                self.assertEqual('<article class="post compact">' in page, p["compact"])
                self.assertEqual("What shipped" in page, bool(p.get("shipped")))
                self.assertEqual(page.count('class="callout-lines"'), 1 if p["callouts"] else 0)
                self.assertEqual(page.count('class="sidenote"'), p["note_count"])

    def test_the_test_posts_cover_every_case_on_the_preview(self):
        tests = [p for p in self.posts if p["draft"] and p["author"] == "mima-labs"]
        if not tests:
            self.skipTest("no test posts left (removed before publishing)")
        self.assertTrue(any(p["compact"] and not p.get("shipped") for p in tests), "compact sleeve without `shipped`")
        self.assertTrue(any(3 <= len(p["callouts"]) <= 5 for p in tests), "a figure with callouts")
        self.assertTrue(any(p["note_count"] >= 2 for p in tests), "sidenotes")


class LearnBuildHooks(unittest.TestCase):
    def test_nav_link(self):
        self.assertEqual(build.nav_link("/learn/", "Learn", "/learn/"), '<a href="/learn/" aria-current="page">Learn</a>')
        self.assertEqual(build.nav_link("/learn/", "Learn", "/learn/x/"), '<a href="/learn/" aria-current="true">Learn</a>')
        self.assertEqual(build.nav_link("/learn/", "Learn", "/labs/"), '<a href="/learn/">Learn</a>')

    def test_bar_has_home_labs_and_guides_but_no_learn(self):
        # Learn is for agents (#59): it is linked from the footer, not the bar.
        for path in ("/learn/", "/learn/a-guide/", "/guides/", "/guides/a-guide/", "/labs/", "/labs/a-post/"):
            page = build.head("T", "D", path, {})
            nav = re.search(r'<nav class="bar-nav"[^>]*>(.*?)</nav>', page, re.S).group(1)
            self.assertEqual(re.findall(r'href="([^"]*)"', nav), ["/", "/labs/", "/guides/"], path)
        self.assertIn('<a href="/learn/">Learn</a>', build.foot())

    def test_og_key_for_labs(self):
        self.assertEqual(build.og_key("/labs/"), "labs")
        self.assertEqual(build.og_key("/labs/a-post/"), "labs-a-post")
        self.assertEqual(build.og_key("/labs/drafts/a-post/"), "labs-drafts-a-post")
        self.assertEqual(build.og_key("/learn/a-guide/"), "a-guide")

    def test_sitemap_takes_extra_rows(self):
        a = {"url": "/learn/one/", "updated_d": datetime.date(2026, 3, 1)}
        xml = build.sitemap([{"url": "/learn/topics/t/", "articles": [a]}], [a],
                            more=[("/labs/", datetime.date(2026, 4, 1))])
        self.assertIn("<url><loc>https://www.mima.social/labs/</loc><lastmod>2026-04-01</lastmod></url>", xml)
        ET.fromstring(xml)

    def test_put_section_adds_replaces_and_removes(self):
        text = "# Mima\n\n## Learn\n\nold\n\n## Optional\n\n- x\n"
        added = build.put_section(text, "Labs", "## Labs\n\nnew\n")
        self.assertEqual(added, "# Mima\n\n## Learn\n\nold\n\n## Labs\n\nnew\n\n## Optional\n\n- x\n")
        self.assertEqual(build.put_section(added, "Labs", "## Labs\n\nnewer\n"),
                         "# Mima\n\n## Learn\n\nold\n\n## Labs\n\nnewer\n\n## Optional\n\n- x\n")
        self.assertEqual(build.put_section(added, "Labs", ""), text)   # nothing published: section goes
        self.assertEqual(build.put_section(text, "Labs", ""), text)    # and is not added


if __name__ == "__main__":
    unittest.main()
