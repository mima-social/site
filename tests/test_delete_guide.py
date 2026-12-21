"""Regression tests for the 0.8.1 delete guide (PR #91 review, round 2).

Deleting is irreversible, so each claim the review found wrong is pinned here,
in the source and in every built copy a reader or an agent sees. Proof for each
rule is in mima-social/desktop at v0.8.1 (cited per test).
"""

import pathlib
import re
import unittest

import _paths  # noqa: F401
import build

ROOT = _paths.ROOT
SLUG = "delete-cross-post-every-network"
SOURCE = ROOT / "learn-src" / "articles" / "10-delete-cross-post-every-network.md"
BUILT_MD = ROOT / "learn" / f"{SLUG}.md"
BUILT_HTML = ROOT / "learn" / SLUG / "index.html"
LLMS = ROOT / "llms.txt"
PRODUCT = ROOT / "PRODUCT.md"
CROSSPOST = ROOT / "learn-src" / "articles" / "01-cross-post-bluesky-x-linkedin-mastodon-mac.md"
SUBSTACK = ROOT / "learn-src" / "articles" / "07-substack-notes-desktop-app-mac.md"


def text(path: pathlib.Path) -> str:
    """The words a reader sees: tags dropped, entities and whitespace folded."""
    raw = path.read_text(encoding="utf-8")
    if path.suffix == ".html":
        raw = re.sub(r"<[^>]+>", "", raw)
        raw = raw.replace("&#x27;", "'").replace("&#39;", "'").replace("&quot;", '"').replace("&amp;", "&")
        raw = raw.replace("&rsquo;", "'").replace("’", "'")
    raw = raw.replace("**", "")
    return re.sub(r"\s+", " ", raw)


GUIDE_COPIES = (SOURCE, BUILT_MD, BUILT_HTML)


class WholeSendWarning(unittest.TestCase):
    """Finding 1. useCopiesCanDelete.ts:7-9 and posts.ts:2039-2071: Delete acts on
    the whole crosspost group or queued send, and copies with different text sit
    on separate cards, so the clicked card can omit a copy that goes too."""

    WARNING = "including copies this card doesn't show"

    def test_every_copy_warns_that_delete_takes_the_whole_send(self):
        for path in GUIDE_COPIES:
            with self.subTest(path=path.name):
                self.assertIn(self.WARNING, text(path))

    def test_the_warning_comes_before_the_confirmation_step(self):
        for path in (SOURCE, BUILT_MD):
            with self.subTest(path=path.name):
                body = text(path)
                steps = body.index("How to delete a cross-post")
                warn = body.find(self.WARNING, steps)
                confirm = body.index("in a box titled Delete post", steps)
                self.assertNotEqual(warn, -1)
                self.assertLess(warn, confirm)


class OfflineAndLateDeletes(unittest.TestCase):
    """Finding 2. posts.ts:4558-4586 sends nothing when known offline, but
    posts.ts:2002-2016 reports a copy unconfirmed on a drop or timeout while its
    delete may still land (reportLateSuccess, useTimeline.ts:2162-2168)."""

    def test_no_copy_claims_nothing_is_deleted_or_that_mima_stops(self):
        for path in GUIDE_COPIES:
            with self.subTest(path=path.name):
                body = text(path)
                self.assertNotIn("If you are offline, nothing is deleted", body)
                self.assertNotIn("Mima stops and tells you", body)
                self.assertNotIn("the copies that are still up", body)

    def test_every_copy_says_a_delete_in_flight_can_still_go_through(self):
        for path in GUIDE_COPIES:
            with self.subTest(path=path.name):
                self.assertIn("can still go through", text(path))


class NoDeleteReasonsAreExamples(unittest.TestCase):
    """Finding 3. posts.ts:2100-2104 refuses for a missing connector, a connector
    that can't delete, or a kind its network can't delete; useCopiesCanDelete.ts:9-13
    counts a lookup still loading or unknown as "can't". X and LinkedIn are examples."""

    def faq(self, question):
        pairs = dict(build.faq_pairs(SOURCE.read_text(encoding="utf-8")))
        return pairs[question]

    def test_the_faq_gives_x_and_linkedin_as_examples_not_the_only_reason(self):
        answer = self.faq("Why is there no Delete button on my post?")
        self.assertNotIn("At least one copy of it is on X or LinkedIn", answer)
        self.assertIn("for example", answer.lower())
        self.assertIn("account", answer)
        self.assertIn("another card", answer)

    def test_the_summary_names_x_and_linkedin_as_examples(self):
        for path in (SOURCE, BUILT_MD, LLMS):
            with self.subTest(path=path.name):
                body = text(path)
                self.assertNotIn("a post that also went to X or LinkedIn has no Delete button", body)
                self.assertIn("such as one on X or LinkedIn", body)

    def test_what_it_doesnt_do_names_other_reasons(self):
        body = text(SOURCE)
        self.assertIn("can't yet confirm", body)


class SendingCopiesCount(unittest.TestCase):
    """Finding 4. posts.ts:2083-2106 (and :4491-4494): a sibling still sending
    (queueStatus 'pending') must be deletable too, since it can post before the click."""

    def test_the_guide_says_a_copy_still_sending_counts(self):
        for path in GUIDE_COPIES:
            with self.subTest(path=path.name):
                self.assertIn("still sending", text(path))

    def test_product_md_no_longer_says_only_posted_copies_count(self):
        body = text(PRODUCT)
        self.assertNotIn("only when every posted copy can be deleted", body)
        self.assertIn("still sending", body)


class DiscardIsLocal(unittest.TestCase):
    """Finding 5. PostCard.tsx:1548-1557 and useTimeline.ts:2119-2123: a
    "Probably posted" card's Discard removes it from Mima only; a Delete of a
    posted card refuses to call such a copy gone (posts.ts:1885, unsent.ts:191-194,
    useTimeline.ts:2017-2020)."""

    def test_the_guide_separates_discard_from_deleting_on_the_network(self):
        for path in GUIDE_COPIES:
            with self.subTest(path=path.name):
                body = text(path)
                self.assertIn("Probably posted", body)
                self.assertIn("removes it from Mima only", body)


class FormerHandleException(unittest.TestCase):
    """Finding 6. docs/data-model.md:871-878: own posts under a former handle may
    still age out. llms.txt must keep that exception next to the keep rule."""

    def test_llms_txt_keeps_the_former_handle_exception(self):
        line = next(l for l in LLMS.read_text(encoding="utf-8").splitlines()
                    if l.startswith("- Delete a cross-post (since 0.8.1)"))
        self.assertIn("stay in Mima until you delete them on the network", line)
        self.assertIn("changed your handle", line)


class RelatedGuides(unittest.TestCase):
    """The cross-posting and Substack guides repeat the rule: same whole-send fact."""

    def test_related_guides_say_delete_takes_every_copy_of_the_send(self):
        for path in (CROSSPOST, SUBSTACK):
            with self.subTest(path=path.name):
                self.assertIn("including copies on other cards", text(path))

    def test_related_guides_give_x_and_linkedin_as_examples(self):
        for path in (CROSSPOST, SUBSTACK):
            with self.subTest(path=path.name):
                body = text(path)
                self.assertIn("such as one on X or LinkedIn", body)
                self.assertNotIn("and not to X or LinkedIn, goes from every network", body)


if __name__ == "__main__":
    unittest.main()
