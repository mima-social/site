"""Capture each changing frame and reuse only fully settled stills."""

import importlib.util
import pathlib
import sys
import tempfile
import unittest
from unittest import mock

import _paths

spec = importlib.util.spec_from_file_location("animate", _paths.ROOT / "app-shots" / "animate.py")
animate = importlib.util.module_from_spec(spec)
# animate imports sibling modules. Keep app-shots/build.py off the test path.
with mock.patch.object(sys, "path", sys.path.copy()):
    spec.loader.exec_module(animate)


class Captures(unittest.TestCase):
    def test_fade_then_hold_and_never_reuse_a_moving_step(self):
        scene = {"fps": 10, "steps": [
            {"view": "a", "ms": 300},
            {"view": "b", "ms": 500},
            {"view": "c", "ms": 300, "fade": 0},
            {"view": "d", "ms": 300, "clock": True},
            {"view": "e", "ms": 300, "to": "button"},
            {"view": "f", "ms": 600, "click": True},
        ]}
        times = animate.frame_times(scene)
        self.assertEqual(animate.capture_indices(scene, times),
                         [0, 0, 0, 3, 4, 5, 5, 5, 8, 8, 8] + list(range(11, 23)))

    def test_each_numbered_png_exists_and_the_poster_can_be_a_repeat(self):
        scene = {"fps": 5, "size": (100, 100), "steps": [{"view": "a", "ms": 600}]}
        def shoot(url, path, size):
            path.write_text(url)

        with tempfile.TemporaryDirectory() as folder, mock.patch.object(animate, "shoot", side_effect=shoot) as shot:
            tmp = pathlib.Path(folder)
            animate.capture_frames(scene, animate.frame_times(scene), "player?scene=a", tmp)
            shot.assert_called_once()
            for i in range(3):
                self.assertEqual((tmp / f"f{i:05d}.png").read_text(), "player?scene=a&t=0")
