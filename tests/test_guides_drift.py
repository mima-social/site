"""Tests for tools/guides_drift.py: which guides and pictures are behind a Mima release (#53).

Each test builds a small site tree in a temporary folder (guides, partials,
Learn articles and picture sidecars) and reads the report for a release tag.
"""

import io
import json
import pathlib
import subprocess
import tempfile
import unittest

import _paths  # noqa: F401
import guides_drift

GUIDE = "---\ntitle: T\nslug: {slug}\nsummary: S\nsection: Get started\nupdated: 2026-11-30\napp_version: {version}\n---\n\n"
ARTICLE = "---\ntitle: T\nslug: {slug}\nsummary: S\ntopic: Agents\nupdated: 2026-11-30\n---\n\n"
STEP = "1. Select **Go**.\n\n   ![Alt](/site-assets/app/{name} \"Caption\")\n"


class Drift(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = pathlib.Path(tmp.name)
        for folder in ("guides-src/guides", "learn-src/articles", "content/partials", "site-assets/app"):
            (self.root / folder).mkdir(parents=True)

    def guide(self, slug, version, body="<!-- steps -->\n1. Do it.\n"):
        (self.root / "guides-src/guides" / f"{slug}.md").write_text(GUIDE.format(slug=slug, version=version) + body)

    def article(self, slug, body):
        (self.root / "learn-src/articles" / f"{slug}.md").write_text(ARTICLE.format(slug=slug) + body)

    def partial(self, name, text):
        (self.root / "content/partials" / f"{name}.md").write_text(text)

    def picture(self, name, **sidecar):
        """A picture's sidecar. Call with no fields for a picture that has none."""
        if sidecar:
            (self.root / "site-assets/app" / f"{name}.json").write_text(json.dumps(sidecar))

    def report(self, tag="v0.7.0"):
        return guides_drift.report(self.root, tag)

    def run_main(self, *argv):
        out = io.StringIO()
        code = guides_drift.main(["--root", str(self.root), *argv], out=out)
        return code, out.getvalue()

    # ---- guides

    def test_a_guide_older_than_the_tag_is_listed(self):
        self.guide("old", "0.6.0")
        r = self.report()
        self.assertEqual([(g["slug"], g["app_version"]) for g in r["guides"]], [("old", "0.6.0")])
        self.assertEqual(r["guides"][0]["file"], "guides-src/guides/old.md")
        self.assertTrue(r["stale"])

    def test_an_up_to_date_guide_with_an_up_to_date_picture_is_not_listed(self):
        self.guide("fresh", "0.7.0", STEP.format(name="a.webp"))
        self.picture("a.webp", appVersion="0.7.0")
        r = self.report()
        self.assertEqual((r["guides"], r["pictures"], r["learn"]), ([], [], []))
        self.assertFalse(r["stale"])

    def test_versions_compare_as_numbers(self):
        self.guide("nine", "0.9.0")
        self.guide("ten", "0.10.0")
        self.assertEqual([g["slug"] for g in self.report("v0.10.0")["guides"]], ["nine"])

    def test_a_guide_newer_than_the_tag_is_not_listed(self):
        self.guide("ahead", "0.8.0")
        self.assertEqual(self.report("v0.7.0")["guides"], [])

    # ---- pictures

    def test_a_picture_older_than_the_tag_is_listed_with_its_guide(self):
        self.guide("g", "0.7.0", STEP.format(name="old.webp"))
        self.picture("old.webp", appVersion="0.6.0")
        r = self.report()
        self.assertEqual(r["pictures"], [{"picture": "/site-assets/app/old.webp", "appVersion": "0.6.0",
                                          "why": "older", "guides": ["g"]}])
        self.assertEqual(r["guides"], [])
        self.assertTrue(r["stale"])

    def test_a_picture_with_a_null_version_is_listed_as_unverified(self):
        self.guide("g", "0.7.0", STEP.format(name="unknown.webp"))
        self.picture("unknown.webp", appVersion=None, prompt="Origin")
        self.assertEqual(self.report()["pictures"], [{"picture": "/site-assets/app/unknown.webp", "appVersion": None,
                                                      "why": "unverified", "guides": ["g"]}])

    def test_a_picture_with_no_sidecar_or_no_version_field_is_unverified(self):
        self.guide("g", "0.7.0", STEP.format(name="bare.webp") + STEP.format(name="unstamped.webp"))
        self.picture("unstamped.webp", prompt="Origin")
        why = {p["picture"].rsplit("/", 1)[1]: p["why"] for p in self.report()["pictures"]}
        self.assertEqual(why, {"bare.webp": "no sidecar", "unstamped.webp": "unverified"})

    def test_a_picture_in_an_included_partial_counts_for_the_guide(self):
        self.partial("howto", STEP.format(name="clip.mp4"))
        self.guide("g", "0.7.0", "<!-- include: howto -->\n")
        self.guide("h", "0.7.0", "<!-- include: howto -->\n")
        self.picture("clip.mp4", appVersion=None)
        self.assertEqual(self.report()["pictures"], [{"picture": "/site-assets/app/clip.mp4", "appVersion": None,
                                                      "why": "unverified", "guides": ["g", "h"]}])

    def test_a_picture_only_a_learn_article_uses_is_not_listed(self):
        self.guide("g", "0.7.0")
        self.article("a", "![Alt](/site-assets/app/learn-only.webp)\n")
        self.assertEqual(self.report()["pictures"], [])

    # ---- Learn articles

    def test_a_learn_article_that_includes_a_stale_guides_partial_is_listed(self):
        self.partial("howto", "<!-- steps -->\n1. Do it.\n")
        self.guide("old", "0.6.0", "<!-- include: howto -->\n")
        self.article("uses-it", "Intro.\n\n<!-- include: howto -->\n")
        self.article("plain", "No include here.\n")
        self.assertEqual(self.report()["learn"], [{"slug": "uses-it", "file": "learn-src/articles/uses-it.md",
                                                   "partial": "howto", "guides": ["old"]}])

    def test_a_learn_article_is_listed_when_the_partial_holds_a_stale_picture(self):
        self.partial("howto", STEP.format(name="old.webp"))
        self.guide("g", "0.7.0", "<!-- include: howto -->\n")
        self.article("uses-it", "<!-- include: howto -->\n")
        self.picture("old.webp", appVersion="0.6.0")
        self.assertEqual([(a["slug"], a["guides"]) for a in self.report()["learn"]], [("uses-it", ["g"])])

    def test_a_learn_article_is_not_listed_when_the_guides_partial_is_up_to_date(self):
        self.partial("howto", STEP.format(name="a.webp"))
        self.guide("g", "0.7.0", "<!-- include: howto -->\n" + STEP.format(name="other.webp"))
        self.article("uses-it", "<!-- include: howto -->\n")
        self.picture("a.webp", appVersion="0.7.0")
        self.picture("other.webp", appVersion=None)  # stale, but not in the partial the article shares
        r = self.report()
        self.assertEqual(r["learn"], [])
        self.assertEqual([p["picture"] for p in r["pictures"]], ["/site-assets/app/other.webp"])

    # ---- the command

    def test_main_prints_a_plain_text_report_and_exits_0_when_something_is_stale(self):
        self.partial("howto", STEP.format(name="old.webp"))
        self.guide("old", "0.6.0", "<!-- include: howto -->\n")
        self.article("uses-it", "<!-- include: howto -->\n")
        self.picture("old.webp", appVersion=None)
        code, text = self.run_main("v0.7.0")
        self.assertEqual(code, 0)
        self.assertIn("v0.7.0", text)
        self.assertIn("old: app_version 0.6.0 (guides-src/guides/old.md)", text)
        self.assertIn("/site-assets/app/old.webp: unverified", text)
        self.assertIn("uses-it: includes `howto`", text)

    def test_main_says_nothing_is_stale(self):
        self.guide("fresh", "0.7.0", STEP.format(name="a.webp"))
        self.picture("a.webp", appVersion="0.7.0")
        code, text = self.run_main("0.7.0")
        self.assertEqual(code, 0)
        self.assertIn("Nothing stale", text)
        self.assertIn("1 guide and 1 picture", text)

    def test_main_json_is_the_report(self):
        self.guide("old", "0.6.0")
        code, text = self.run_main("v0.7.0", "--json")
        self.assertEqual(code, 0)
        data = json.loads(text)
        self.assertEqual(data["tag"], "v0.7.0")
        self.assertEqual([g["slug"] for g in data["guides"]], ["old"])
        self.assertTrue(data["stale"])

    def test_without_a_release_it_says_so_and_still_lists_unverified_pictures(self):
        self.guide("g", "0.6.0", STEP.format(name="unknown.webp"))
        self.picture("unknown.webp", appVersion=None)
        r = guides_drift.report(self.root, None)
        self.assertIsNone(r["tag"])
        self.assertEqual(r["guides"], [])  # no release to compare with, and none is guessed
        self.assertEqual([p["why"] for p in r["pictures"]], ["unverified"])
        text = guides_drift.text(r)
        self.assertIn("Latest release unknown", text)
        self.assertIn("/site-assets/app/unknown.webp: unverified", text)

    def test_a_tag_that_is_not_a_version_is_treated_as_unknown(self):
        self.guide("g", "0.6.0")
        code, text = self.run_main("banana")
        self.assertEqual(code, 0)
        self.assertIn("Latest release unknown", text)


class LatestTag(unittest.TestCase):
    def test_reads_the_latest_release_from_gh(self):
        seen = []

        def run(cmd, **kw):
            seen.append(cmd)
            return subprocess.CompletedProcess(cmd, 0, stdout='{"tagName":"v0.7.0"}\n', stderr="")

        self.assertEqual(guides_drift.latest_tag(run=run), "v0.7.0")
        self.assertEqual(seen[0][:5], ["gh", "release", "view", "-R", "mima-social/desktop"])

    def test_is_none_when_gh_fails_or_is_missing(self):
        def refused(cmd, **kw):
            return subprocess.CompletedProcess(cmd, 1, stdout="", stderr="HTTP 404")

        def missing(cmd, **kw):
            raise FileNotFoundError("gh")

        self.assertIsNone(guides_drift.latest_tag(run=refused))
        self.assertIsNone(guides_drift.latest_tag(run=missing))


if __name__ == "__main__":
    unittest.main()
