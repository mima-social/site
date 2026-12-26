"""Rebuilding pages should leave unchanged files alone."""

import os
import pathlib
import tempfile
import unittest

import _paths  # noqa: F401
import build


class Rebuild(unittest.TestCase):
    def test_unchanged_bytes_keep_timestamp_and_changed_bytes_are_replaced(self):
        with tempfile.TemporaryDirectory() as tmp:
            page = pathlib.Path(tmp) / "guide" / "index.html"
            build.write_if_changed(page, "café\n")
            os.utime(page, (100, 100))
            build.write_if_changed(page, "café\n")
            self.assertEqual(page.stat().st_mtime, 100)
            build.write_if_changed(page, "updated\n")
            self.assertEqual(page.read_bytes(), b"updated\n")

    def test_remove_old_slug_but_keep_current_pages_and_shared_assets(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            page = root / "current" / "index.html"
            build.write_if_changed(page, "page")
            build.write_if_changed(root / "old" / "index.html", "old")
            for name in ("old.md", "learn.css", "learn.js"):
                (root / name).touch()
            build.prune(root, {page})
            self.assertTrue(page.exists())
            self.assertTrue((root / "learn.css").exists())
            self.assertTrue((root / "learn.js").exists())
            self.assertFalse((root / "old").exists())
            self.assertFalse((root / "old.md").exists())
