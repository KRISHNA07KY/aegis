"""AEGIS Sentinel - Configuration Unit Tests."""

import unittest
from pathlib import Path

from config.constants import APP_NAME, APP_VERSION, NAVIGATION_ITEMS
from config.settings import settings
from config.theme import ThemeColors, ThemeStyle


class TestConfig(unittest.TestCase):
    """Test suite for application configuration constants and paths."""

    def test_app_constants(self):
        self.assertEqual(APP_NAME, "AEGIS Sentinel")
        self.assertEqual(APP_VERSION, "0.3.0")
        self.assertEqual(len(NAVIGATION_ITEMS), 12)

    def test_settings_paths(self):
        self.assertTrue(isinstance(settings.paths.root_dir, Path))
        self.assertTrue(settings.paths.logs_dir.exists())
        self.assertEqual(settings.window.default_width, 1400)

    def test_theme_stylesheet(self):
        stylesheet = ThemeStyle.get_stylesheet()
        self.assertIn(ThemeColors.BG_DARK, stylesheet)
        self.assertIn("QPushButton", stylesheet)


if __name__ == "__main__":
    unittest.main()
