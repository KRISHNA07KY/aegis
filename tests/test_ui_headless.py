"""AEGIS Sentinel - Headless UI Unit Tests."""

import os
import sys
import unittest
from PySide6.QtWidgets import QApplication

from ui.main_window import MainWindow
from ui.sidebar import Sidebar


class TestUIHeadless(unittest.TestCase):
    """Test suite for PySide6 MainWindow and Sidebar initialization without blocking GUI."""

    @classmethod
    def setUpClass(cls):
        os.environ["QT_QPA_PLATFORM"] = "offscreen"
        if not QApplication.instance():
            cls.app = QApplication(sys.argv)
        else:
            cls.app = QApplication.instance()

    def test_main_window_instantiation(self):
        window = MainWindow()
        self.assertIsNotNone(window)
        self.assertEqual(len(window.page_instances), 12)
        self.assertIn("dashboard", window.page_instances)
        self.assertIn("dataset_manager", window.page_instances)
        self.assertIn("user_management", window.page_instances)

    def test_sidebar_navigation(self):
        window = MainWindow()
        window.sidebar.select_page("investigations", emit_signal=True)
        current_widget = window.stacked_widget.currentWidget()
        self.assertEqual(current_widget, window.page_instances["investigations"])


if __name__ == "__main__":
    unittest.main()
