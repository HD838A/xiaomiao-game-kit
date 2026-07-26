import sys
import unittest
from pathlib import Path


DEVICE = Path(__file__).resolve().parents[1] / "device"
sys.path.insert(0, str(DEVICE))

from xiaomiao.launcher import Launcher


class LauncherTests(unittest.TestCase):
    def setUp(self):
        self.launcher = Launcher.__new__(Launcher)
        self.launcher.page = 0
        self.launcher.selected = 0

    def test_first_page_has_five_slots_and_keeps_hardware_test_unumbered(self):
        self.assertEqual(10, self.launcher._page_count())
        self.assertEqual((0, 5), self.launcher._page_bounds())
        self.assertEqual("HARDWARE TEST", self.launcher._label(0))
        self.assertEqual("1 SNAKE", self.launcher._label(1))
        self.assertEqual("2 BREAKOUT", self.launcher._label(2))
        self.assertEqual("4 GOMOKU", self.launcher._label(4))
        self.assertEqual("5 MAZE", self.launcher._label(5))

    def test_page_navigation_can_reach_empty_pages_and_return(self):
        self.launcher.selected = 4
        self.launcher._change_page(1)
        self.assertEqual(1, self.launcher.page)
        self.assertEqual(5, self.launcher.selected)
        self.assertEqual((5, 6), self.launcher._page_bounds())
        self.launcher._change_page(-1)
        self.assertEqual(0, self.launcher.page)
        self.assertEqual(0, self.launcher.selected)

    def test_pages_after_second_are_normalized_empty_pages(self):
        for page in range(2, self.launcher.PAGE_COUNT):
            self.assertEqual(
                (page * self.launcher.PAGE_SIZE, page * self.launcher.PAGE_SIZE),
                self.launcher._page_bounds(page),
            )

    def test_up_down_wrap_inside_current_page(self):
        self.launcher.selected = 0
        self.launcher._move_selection(-1)
        self.assertEqual(4, self.launcher.selected)
        self.launcher._move_selection(1)
        self.assertEqual(0, self.launcher.selected)

    def test_return_to_first_page_resets_page_and_selection(self):
        self.launcher.page = 1
        self.launcher.selected = 5
        self.launcher._return_to_first_page()
        self.assertEqual(0, self.launcher.page)
        self.assertEqual(0, self.launcher.selected)
