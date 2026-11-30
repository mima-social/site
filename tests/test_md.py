"""Characterization tests for learn-src/md.py, the Markdown step behind every
Learn page. They pin today's output; change them only on purpose."""

import unittest

import _paths  # noqa: F401
import md


class Slugify(unittest.TestCase):
    def test_lowercases_strips_tags_and_punctuation(self):
        self.assertEqual(md.slugify("Hello, <em>World</em> -- 2026!"), "hello-world-2026")

    def test_collapses_spaces_and_hyphens(self):
        self.assertEqual(md.slugify("  Cross-post   to  - Bluesky  "), "cross-post-to-bluesky")


class FrontMatter(unittest.TestCase):
    def test_splits_flat_keys_from_body(self):
        meta, body = md.front_matter('---\ntitle: "Hi: there"\n# note: skipped\nslug: hi\n---\n\nBody\n')
        self.assertEqual(meta, {"title": "Hi: there", "slug": "hi"})
        self.assertEqual(body, "Body\n")

    def test_no_front_matter(self):
        self.assertEqual(md.front_matter("Just text\n"), ({}, "Just text\n"))


class Inline(unittest.TestCase):
    def test_link(self):
        self.assertEqual(md.inline("See [docs](https://x.io)."), 'See <a href="https://x.io">docs</a>.')

    def test_code_is_escaped_and_not_formatted(self):
        self.assertEqual(md.inline("`a<b> **x**`"), "<code>a&lt;b&gt; **x**</code>")

    def test_emphasis(self):
        self.assertEqual(md.inline("**bold** and *it*"), "<strong>bold</strong> and <em>it</em>")

    def test_lone_asterisks_and_html_are_left_as_text(self):
        self.assertEqual(md.inline("2*3*4 & <tag>"), "2*3*4 &amp; &lt;tag&gt;")


class ToHtml(unittest.TestCase):
    def test_table_with_right_aligned_column(self):
        out, headings = md.to_html("| A | B |\n|---|--:|\n| 1 | 2 |")
        self.assertEqual(out, '<div class="table-wrap"><table><thead><tr><th scope="col">A</th>'
                              '<th scope="col" class="num">B</th></tr></thead><tbody><tr><td>1</td>'
                              '<td class="num">2</td></tr></tbody></table></div>')
        self.assertEqual(headings, [])

    def test_wide_table_scrolls(self):
        out, _ = md.to_html("| a | b | c | d | e |\n|---|---|---|---|---|\n| 1 | 2 | 3 | 4 | 5 |")
        self.assertTrue(out.startswith('<div class="table-wrap wide" tabindex="0" role="region"'))

    def test_nested_list(self):
        out, _ = md.to_html("- one\n- two\n  - nested")
        self.assertEqual(out, "<ul><li>one</li><li>two<ul><li>nested</li></ul></li></ul>")

    def test_ordered_list(self):
        out, _ = md.to_html("1. first\n2. second")
        self.assertEqual(out, "<ol><li>first</li><li>second</li></ol>")

    def test_heading_ids_are_unique_and_collected(self):
        out, headings = md.to_html("## Intro\n\n## Intro\n\n### Sub {#custom}")
        self.assertEqual(out, '<h2 id="intro">Intro</h2>\n<h2 id="intro-2">Intro</h2>\n<h3 id="custom">Sub</h3>')
        self.assertEqual(headings, [(2, "intro", "Intro"), (2, "intro-2", "Intro"), (3, "custom", "Sub")])


if __name__ == "__main__":
    unittest.main()


class VideoFigure(unittest.TestCase):
    """An .mp4 alone on its line is an animation from app-shots/animate.py."""

    def test_mp4_becomes_a_video_with_its_poster_and_caption(self):
        html_out, _ = md.to_html('![Clicking Connect](/site-assets/app/connect.mp4 "Connect in one click.")\n')
        self.assertIn('<figure class="motion"><video src="/site-assets/app/connect.mp4"', html_out)
        self.assertIn('poster="/site-assets/app/connect-poster.webp"', html_out)
        self.assertIn('aria-label="Clicking Connect"', html_out)
        self.assertIn("<figcaption>Connect in one click.</figcaption></figure>", html_out)

    def test_video_has_controls_and_never_autoplays_from_markup(self):
        html_out, _ = md.to_html("![A](/site-assets/app/a.mp4)\n")
        video = html_out[html_out.index("<video"):html_out.index(">", html_out.index("<video"))]
        for attr in ("controls", "muted", "loop", "playsinline", 'preload="none"'):
            self.assertIn(attr, video)
        self.assertNotIn("autoplay", video)

    def test_image_figures_are_unchanged(self):
        html_out, _ = md.to_html('![Alt](/site-assets/app/board.webp "Cap")\n')
        self.assertEqual(html_out.strip(), '<figure><img src="/site-assets/app/board.webp" alt="Alt" loading="lazy"><figcaption>Cap</figcaption></figure>')


class Steps(unittest.TestCase):
    """Numbered steps (#52): an ordered list becomes <ol class="steps"> when one
    of its items carries a picture, an image alone on an indented line."""

    BODY = ("Intro.\n\n"
            "1. Open **Settings > Connectors**.\n\n"
            '   ![The Connectors tab](/site-assets/app/a.webp "Caption one")\n'
            "2. Select [Connect](/x/) now.\n"
            "3. Quit and reopen.\n\n"
            "   ![The flow, start to end](/site-assets/app/b.mp4)\n\n"
            "After.\n")

    def test_list_with_pictures_renders_steps_with_a_figure_per_picture(self):
        out, _ = md.to_html(self.BODY)
        self.assertEqual(out.count('<ol class="steps">'), 1)
        self.assertEqual(out.count("<li"), 3)
        self.assertIn('<li id="step-1"><p>Open <strong>Settings &gt; Connectors</strong>.</p>'
                      '<figure><img src="/site-assets/app/a.webp" alt="The Connectors tab" loading="lazy">'
                      "<figcaption>Caption one</figcaption></figure></li>", out)
        self.assertIn('<li id="step-2"><p>Select <a href="/x/">Connect</a> now.</p></li>', out)
        self.assertIn('<figure class="motion"><video src="/site-assets/app/b.mp4"', out)
        self.assertTrue(out.endswith("</li></ol>\n<p>After.</p>"))

    def test_steps_data_matches_the_list_items(self):
        self.assertEqual(md.steps(self.BODY), [
            {"id": "step-1", "text": "Open Settings > Connectors.", "image": "/site-assets/app/a.webp"},
            {"id": "step-2", "text": "Select Connect now.", "image": None},
            {"id": "step-3", "text": "Quit and reopen.", "image": "/site-assets/app/b-poster.webp"},
        ])

    def test_two_step_lists_number_their_ids_through(self):
        body = "1. One.\n\n   ![A](/a.webp)\n\nBetween.\n\n1. Two.\n\n   ![B](/b.webp)\n"
        self.assertEqual([s["id"] for s in md.steps(body)], ["step-1", "step-2"])

    def test_a_step_keeps_its_nested_list(self):
        out, _ = md.to_html("1. Pick one:\n   - this\n   - that\n\n   ![A](/a.webp)\n2. Done.\n")
        self.assertIn('<li id="step-1"><p>Pick one:</p><ul><li>this</li><li>that</li></ul><figure>', out)

    def test_list_without_pictures_is_not_steps(self):
        out, _ = md.to_html("1. first\n2. second")
        self.assertEqual(out, "<ol><li>first</li><li>second</li></ol>")
        self.assertEqual(md.steps("1. first\n2. second"), [])

    def test_bullets_with_a_picture_are_not_steps(self):
        self.assertEqual(md.steps("- one\n\n  ![A](/a.webp)\n"), [])


class StepsMarker(unittest.TestCase):
    """`<!-- steps -->` on the line above an ordered list makes it numbered
    steps even when no step has a picture."""

    def test_marked_list_without_pictures_renders_steps(self):
        out, _ = md.to_html("<!-- steps -->\n1. Open it.\n2. Close it.\n\nAfter.\n")
        self.assertEqual(out, '<ol class="steps"><li id="step-1"><p>Open it.</p></li>'
                              '<li id="step-2"><p>Close it.</p></li></ol>\n<p>After.</p>')
        self.assertEqual(len(md.steps("<!-- steps -->\n\n1. Open it.\n2. Close it.\n")), 2)

    def test_marker_applies_to_the_next_list_only(self):
        out, _ = md.to_html("<!-- steps -->\n1. One.\n\nText.\n\n1. Plain.\n")
        self.assertEqual(out.count('<ol class="steps">'), 1)
        self.assertIn("<ol><li>Plain.</li></ol>", out)

    def test_marker_before_something_else_is_dropped(self):
        out, _ = md.to_html("<!-- steps -->\nJust text.\n\n- a bullet\n")
        self.assertEqual(out, "<p>Just text.</p>\n<ul><li>a bullet</li></ul>")
