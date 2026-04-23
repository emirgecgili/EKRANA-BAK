"""
test_tracker.py — Göz takibi birim testleri
Çalıştır: python3 -m pytest tests/
"""

import unittest
from unittest.mock import MagicMock, patch
from src.eye_tracker import EyeTracker
from src.video_player import VideoPlayer
from src.utils import load_settings


class TestEyeTracker(unittest.TestCase):

    def setUp(self):
        self.settings = load_settings()
        self.tracker = EyeTracker(self.settings)

    def test_default_threshold(self):
        self.assertGreater(self.tracker.threshold, 0)

    def test_not_running_initially(self):
        self.assertFalse(self.tracker.is_running)

    def test_callbacks_set(self):
        cb = MagicMock()
        self.tracker.on_face_lost = cb
        self.tracker.on_face_found = cb
        self.assertIsNotNone(self.tracker.on_face_lost)

    def test_update_settings(self):
        new_settings = dict(self.settings)
        new_settings["face_missing_threshold"] = 3.0
        self.tracker.update_settings(new_settings)
        self.assertEqual(self.tracker.threshold, 3.0)


class TestVideoPlayer(unittest.TestCase):

    def setUp(self):
        self.settings = load_settings()
        self.player = VideoPlayer(self.settings)

    def test_not_playing_initially(self):
        self.assertFalse(self.player.is_playing)

    def test_current_is_none_initially(self):
        self.assertIsNone(self.player.current_video)

    def test_reload_does_not_crash(self):
        self.player.reload(self.settings)

    def test_add_remove_video(self):
        fake_path = "/tmp/test_video.mp4"
        # Add
        self.player._videos = []
        self.player.add_video(fake_path)
        self.assertIn(fake_path, self.player.videos)
        # Remove
        self.player.remove_video(fake_path)
        self.assertNotIn(fake_path, self.player.videos)


if __name__ == "__main__":
    unittest.main()