"""Tests for app-shots/provenance.py: the Mima release each app picture records (#53).

provenance.py is loaded by path, not by putting app-shots/ on sys.path:
app-shots/build.py would shadow learn-src/build.py there, and it writes
files when imported.
"""

import datetime
import importlib.util
import json
import pathlib
import re
import tempfile
import unittest
from unittest import mock

import _paths

_spec = importlib.util.spec_from_file_location("provenance", _paths.ROOT / "app-shots" / "provenance.py")
provenance = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(provenance)

WHEN = datetime.datetime(2026, 11, 30, 6, 3, 20, tzinfo=datetime.timezone.utc)
VERSIONS = {"new-view": "0.7.0", "newer-view": "0.8.0"}


class Sidecars(unittest.TestCase):
    def setUp(self):
        patch = mock.patch.object(provenance, "VIEW_VERSIONS", VERSIONS)
        patch.start()
        self.addCleanup(patch.stop)

    def test_a_still_records_the_release_its_view_was_matched_against(self):
        s = provenance.still("new-view", now=WHEN)
        self.assertEqual(s["appVersion"], "0.7.0")
        self.assertIn("app-shots/new-view.html", s["prompt"])
        self.assertIn("mima-social/desktop@v0.7.0", s["prompt"])
        self.assertEqual(s["createdAt"], "2026-11-30T06:03:20.000Z")

    def test_a_view_nobody_matched_to_a_release_is_null_and_names_no_tag(self):
        s = provenance.still("old-view", now=WHEN)
        self.assertIsNone(s["appVersion"])
        self.assertNotIn("@", s["prompt"])
        self.assertIn("not matched to a release", s["prompt"])

    def test_a_scene_takes_the_release_all_its_views_share(self):
        s = provenance.scene("clip", ["new-view", "new-view"], "Alt", 1440, 1200, 12.0, now=WHEN)
        self.assertEqual(s["appVersion"], "0.7.0")
        self.assertEqual((s["alt"], s["width"], s["height"], s["seconds"]), ("Alt", 1440, 1200, 12.0))

    def test_a_scene_over_views_from_different_releases_is_null(self):
        self.assertIsNone(provenance.scene_version(["new-view", "newer-view"]))
        self.assertIsNone(provenance.scene_version(["new-view", "old-view"]))

    def test_the_command_writes_the_sidecar_next_to_the_picture(self):
        with tempfile.TemporaryDirectory() as tmp:
            with mock.patch.object(provenance, "OUT", pathlib.Path(tmp)):
                provenance.write("composer.webp", provenance.still("new-view"), pathlib.Path(tmp))
            data = json.loads((pathlib.Path(tmp) / "composer.webp.json").read_text())
        self.assertEqual(data["appVersion"], "0.7.0")


class CommittedSidecars(unittest.TestCase):
    """The sidecars in site-assets/app/ agree with VIEW_VERSIONS, so a version
    cannot be typed into one sidecar by hand."""

    def sidecars(self):
        return sorted((_paths.ROOT / "site-assets" / "app").glob("*.json"))

    def test_every_sidecar_has_an_app_version_that_is_a_release_or_null(self):
        self.assertTrue(self.sidecars())
        for path in self.sidecars():
            data = json.loads(path.read_text())
            self.assertIn("appVersion", data, path.name)
            if data["appVersion"] is not None:
                self.assertRegex(data["appVersion"], r"^\d+\.\d+\.\d+$", path.name)

    def test_every_still_sidecar_matches_its_views_version(self):
        for path in self.sidecars():
            data = json.loads(path.read_text())
            view = re.search(r"dummy page app-shots/([a-z0-9-]+)\.html", data["prompt"])
            if view:
                self.assertEqual(data["appVersion"], provenance.view_version(view.group(1)), path.name)


if __name__ == "__main__":
    unittest.main()
