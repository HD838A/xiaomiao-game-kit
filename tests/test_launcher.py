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
        self.assertEqual("6 RACING", self.launcher._label(6))
        self.assertEqual("7 TETRIS", self.launcher._label(7))
        self.assertEqual("8 AIR BATTLE", self.launcher._label(8))
        self.assertEqual("9 2048", self.launcher._label(9))
        self.assertEqual("10 PINBALL", self.launcher._label(10))
        self.assertEqual("11 STAR RUN", self.launcher._label(11))
        self.assertEqual("12 JUMP QUEST", self.launcher._label(12))
        self.assertEqual("13 PIXEL DUEL", self.launcher._label(13))
        self.assertEqual("14 TEXT QUEST", self.launcher._label(14))
        self.assertEqual("15 SUDOKU", self.launcher._label(15))
        self.assertEqual("16 CATCH IT", self.launcher._label(16))
        self.assertEqual("17 QUIZ TIME", self.launcher._label(17))
        self.assertEqual("18 DICE DUEL", self.launcher._label(18))
        self.assertEqual("19 MEMORY", self.launcher._label(19))
        self.assertEqual("20 MINES", self.launcher._label(20))

    def test_page_navigation_can_reach_empty_pages_and_return(self):
        self.launcher.selected = 4
        self.launcher._change_page(1)
        self.assertEqual(1, self.launcher.page)
        self.assertEqual(9, self.launcher.selected)
        self.assertEqual((5, 10), self.launcher._page_bounds())
        self.launcher._change_page(-1)
        self.assertEqual(0, self.launcher.page)
        self.assertEqual(4, self.launcher.selected)

    def test_pages_after_fifth_are_normalized_empty_pages(self):
        self.assertEqual((15, 20), self.launcher._page_bounds(3))
        self.assertEqual((20, 23), self.launcher._page_bounds(4))
        for page in range(5, self.launcher.PAGE_COUNT):
            self.assertEqual(
                (page * self.launcher.PAGE_SIZE, page * self.launcher.PAGE_SIZE),
                self.launcher._page_bounds(page),
            )

    def test_pong_is_the_new_last_menu_entry(self):
        self.assertEqual("21 PONG", self.launcher._label(21))
        self.assertEqual("22 BLOCK WORLD", self.launcher._label(22))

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
