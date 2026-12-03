"""The landing page's testimonials (#20): quotes stay exactly as approved.

Each quote was approved word for word on mima-social/site#20. The rule there
is "never paraphrase or edit a quote beyond trimming with '…'", so this test
fails when a quote, its speaker or its link drifts from the issue, when a
photo is loaded from another site, or when a photo loses its provenance
sidecar. To change a quote, change it on the issue first, then here.
"""

import html.parser
import json
import unittest

import _paths

# Exact text from the owner's "Ready to build" comment on #20 (2026-12-01).
# Hugh's link and both later photos came from the owner the same day (PR #74).
# (quote, name, link, photo path)
APPROVED = [
    ("The board is super intuitive and makes glancing through multiple threads so much easier.",
     "Sterling Chin", "https://sterlingchin.com/", "site-assets/people/sterling-chin.webp"),
    ("I don’t open LinkedIn and get distracted by all the “look at me” slop anymore!",
     "Erica Hu", "https://x.com/epricat", "site-assets/people/erica-hu.webp"),
    ("…mima is the product, not my personal data",
     "Hugh Evans", "https://hughevans.dev", "site-assets/people/hugh-evans.webp"),
    ("…I can use LinkedIn at an arms length.",
     "Dan Shaw", "https://x.com/dshaw", "site-assets/people/dan-shaw.webp"),
]


class _Voices(html.parser.HTMLParser):
    """Collects (quote, name, link, photo) for each figure.voice."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.voices = []
        self._cur = None
        self._in = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        classes = (a.get("class") or "").split()
        if tag == "figure" and "voice" in classes:
            self._cur = {"quote": "", "name": "", "link": None, "photo": None}
        elif self._cur is None:
            return
        elif tag == "blockquote":
            self._in = "quote"
        elif tag == "cite":
            self._in = "name"
        elif tag == "a" and self._in == "name":
            self._cur["link"] = a.get("href")
        elif tag == "img":
            self._cur["photo"] = a.get("src")

    def handle_endtag(self, tag):
        if self._cur is None:
            return
        if tag in ("blockquote", "cite"):
            self._in = None
        elif tag == "figure":
            self.voices.append(self._cur)
            self._cur = None

    def handle_data(self, data):
        if self._cur is not None and self._in:
            self._cur[self._in] += data


def voices():
    parser = _Voices()
    parser.feed((_paths.ROOT / "index.html").read_text(encoding="utf-8"))
    return parser.voices


class Testimonials(unittest.TestCase):
    def test_the_page_shows_the_approved_quotes_word_for_word(self):
        shown = [(v["quote"].strip(), v["name"].strip(), v["link"], v["photo"]) for v in voices()]
        self.assertEqual(shown, APPROVED)

    def test_photos_are_local_files_with_a_provenance_sidecar(self):
        for _, name, _, photo in APPROVED:
            if photo is None:
                continue
            self.assertNotRegex(photo, r"^(https?:)?//", name)
            self.assertTrue((_paths.ROOT / photo).is_file(), photo)
            sidecar = json.loads((_paths.ROOT / (photo + ".json")).read_text(encoding="utf-8"))
            for key in ("person", "source", "image", "fetchedAt", "permission"):
                self.assertTrue(sidecar.get(key), f"{photo}.json: {key}")
            self.assertEqual(sidecar["person"], name)


if __name__ == "__main__":
    unittest.main()
