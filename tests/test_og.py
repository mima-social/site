"""The share-card cache should also save work on a warm build."""

import json
import pathlib
import tempfile
import unittest
from unittest import mock

import _paths  # noqa: F401
import og


class Cards(unittest.TestCase):
    def test_repeated_shots_measured_once_per_build(self):
        with mock.patch.object(og, "aspect", return_value=1.5) as probe:
            for _ in range(2):
                probe.reset_mock()
                list(og.pages())
                self.assertGreater(probe.call_count, 0)
                self.assertEqual(probe.call_count, len({call.args[0] for call in probe.call_args_list}))

    def test_warm_build_needs_no_server_and_prunes_only_stale_cards(self):
        with tempfile.TemporaryDirectory() as folder:
            out = pathlib.Path(folder)
            params = {"title": "Example", "shot": og.DEFAULT_SHOT}
            def render(cmd, **kwargs):
                if cmd[0] == "sips":
                    pathlib.Path(cmd[-1]).touch()
                else:
                    pathlib.Path(cmd[-2].removeprefix("--screenshot=")).touch()

            with (mock.patch.object(og, "OUT", out),
                  mock.patch.object(og, "ROOT", out),
                  mock.patch.object(og, "pages", side_effect=lambda: iter([("sample", params)])) as pages,
                  mock.patch.object(og, "serve") as serve,
                  mock.patch.object(og.subprocess, "run", side_effect=render) as run):
                shot = out / og.DEFAULT_SHOT.lstrip("/")
                shot.parent.mkdir(parents=True)
                shot.touch()
                serve.return_value.server_address = ("127.0.0.1", 8000)
                og.main()
                serve.assert_called_once()
                serve.return_value.shutdown.assert_called_once()
                serve.reset_mock()
                pages.reset_mock()
                run.reset_mock()
                (out / "old.jpg").touch()
                (out / "old.jpg.json").touch()
                og.main()
                pages.assert_called_once()
                serve.assert_not_called()
                run.assert_not_called()
                self.assertTrue((out / "sample.jpg").exists())
                self.assertTrue(json.loads((out / "sample.jpg.json").read_text())["inputs"])
                self.assertFalse((out / "old.jpg").exists())
                self.assertFalse((out / "old.jpg.json").exists())
                shot.write_bytes(b"new")
                og.main()
                serve.assert_called_once()
